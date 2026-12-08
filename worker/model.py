# ===== [JJY] 폐렴 예측 모델 (완성) =====
# 과제 1: 모델 파일(worker/models/pneumonia_model.pth)을 메모리에 올려 두고,
#         업로드된 X-ray 이미지로 폐렴 여부를 예측한다.
#
# 모델 파일은 "가중치만" 저장된 state_dict 버전을 쓴다.
#   - 통째 저장본(model.pth)은 GPU(cuda:0)에서 저장돼 있고, 열 때 파일 안의 코드가 실행될 수 있어서
#     안전 모드(weights_only=True)로는 열리지 않는다 → 의료 서버에서는 쓰지 않는다.
#   - 가중치 버전은 구조(SimpleCNN)를 코드로 먼저 만들고 숫자(가중치)만 부어 넣는다.
#
# 사용법 (서비스에서):
#   from worker.model import pneumonia_model
#   result = pneumonia_model.predict("/경로/x.png")   → {"is_pneumonia": True, "confidence": 0.7709}
import logging
from pathlib import Path

import torch
from PIL import Image
from torch import nn
from torchvision import transforms

logger = logging.getLogger(__name__)

MODEL_DIR = Path(__file__).resolve().parent / "models"
MODEL_NAME = "SimpleCNN-Pneumonia-v1"  # 결과에 저장되는 이름. 모델을 바꾸면 이 이름도 바꾼다 (REQ-PRED-001 재사용 기준)
MODEL_PATH = MODEL_DIR / "pneumonia_model.pth"


class SimpleCNN(nn.Module):
    """흑백 1채널 128x128 → 정상(0) / 폐렴(1) 두 칸 점수.
    가중치 파일의 이름표(conv.0, conv.3, fc.1)와 똑같은 모양이어야 load_state_dict 가 된다."""

    def __init__(self) -> None:
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1),  # conv.0
            nn.ReLU(),
            nn.MaxPool2d(2),  # 128 → 64
            nn.Conv2d(16, 32, 3, padding=1),  # conv.3
            nn.ReLU(),
            nn.MaxPool2d(2),  # 64 → 32
        )
        self.fc = nn.Sequential(nn.Flatten(), nn.Linear(32 * 32 * 32, 2))  # fc.1

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.fc(self.conv(x))


class PneumoniaPredictModel:
    def __init__(self, model_path: Path = MODEL_PATH, name: str = MODEL_NAME) -> None:
        self.model_path = model_path
        self.name = name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model: SimpleCNN | None = None
        # 학습 때와 같은 전처리: 흑백 → 128x128 → 0~1 숫자 텐서
        self.transform = transforms.Compose(
            [transforms.Grayscale(), transforms.Resize((128, 128)), transforms.ToTensor()]
        )

    def load(self) -> None:
        """서버 켤 때 한 번만 부른다 (app/main.py lifespan). 요청마다 읽으면 느려진다."""
        model = SimpleCNN().to(self.device)
        # weights_only=True: 숫자(텐서)만 읽고 파일 안의 코드는 실행하지 않는다
        state_dict = torch.load(self.model_path, map_location=self.device, weights_only=True)
        model.load_state_dict(state_dict)
        model.eval()  # 학습 모드 끄기 (예측 전용)
        with torch.no_grad():  # 빈 사진으로 한 번 돌려 두기 (첫 요청만 느려지는 것 방지, 워밍업)
            model(torch.zeros(1, 1, 128, 128, device=self.device))
        self.model = model
        logger.info("폐렴 예측 모델 로드 완료: %s (%s)", self.name, self.device)

    def predict(self, image_path: str | Path) -> dict:
        """이미지 경로 → {"is_pneumonia": bool, "confidence": 0~1}
        confidence 는 모델이 고른 쪽(정상 또는 폐렴)의 확률이다."""
        if self.model is None:
            raise RuntimeError("모델이 로드되지 않았습니다. 서버 시작 시 load()가 불렸는지 확인하세요.")
        image = Image.open(image_path).convert("L")
        x = self.transform(image).unsqueeze(0).to(self.device)  # (1, 1, 128, 128): 맨 앞 1 = 사진 1장
        with torch.no_grad():  # 예측만 하니까 기울기 계산 끄기 (빠르고 메모리 절약)
            probs = torch.softmax(self.model(x), dim=1)[0]  # 두 칸 점수 → 합이 1인 확률
        pred = int(probs.argmax().item())
        return {"is_pneumonia": pred == 1, "confidence": float(probs[pred].item())}


# 서버 전체가 함께 쓰는 모델 하나 (main.py 에서 load, 서비스에서 predict)
pneumonia_model = PneumoniaPredictModel()
