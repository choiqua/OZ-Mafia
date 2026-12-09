# ===== [JJY] 폐렴 예측 모델 (완성) =====
# 과제 1: 모델 파일(worker/models/pneumonia_model.pth)을 메모리에 올려 두고,
#         업로드된 X-ray 이미지로 폐렴 여부를 예측한다.
#
# v2: 과제 샘플(SimpleCNN, 128 흑백)에서 인공지능 트랙 해커톤 모델(ResNet18, 224)로 교체
#   - 샘플 모델은 평가 기준(Recall ≥ 90%, Accuracy ≥ 80%)을 넘지 못해서 바꿨다
#     (평가 결과: docs/6일차_폐렴예측_API_설계.md 4장)
#   - 학습: ImageNet 사전학습 ResNet18 을 흉부 X-ray 로 fine-tuning (정재영 해커톤 실험 resnet18_224_aug_cw)
#
# 모델 파일은 "가중치만" 저장된 state_dict 를 쓴다.
#   - 모델 통째 저장본은 열 때 파일 안의 코드가 실행될 수 있어서 안전 모드(weights_only=True)로 열리지 않는다
#   - 가중치 버전은 구조(resnet18)를 코드로 먼저 만들고 숫자(가중치)만 부어 넣는다
#
# 사용법 (서비스에서):
#   from worker.model import pneumonia_model
#   result = pneumonia_model.predict("/경로/x.png")   → {"is_pneumonia": True, "confidence": 0.9731}
import logging
from pathlib import Path

import torch
from PIL import Image
from torch import nn
from torchvision import models, transforms

logger = logging.getLogger(__name__)

MODEL_DIR = Path(__file__).resolve().parent / "models"
MODEL_NAME = "ResNet18-Pneumonia-v2"  # 결과에 저장되는 이름. 모델을 바꾸면 이 이름도 바꾼다 (REQ-PRED-001 재사용 기준)
MODEL_PATH = MODEL_DIR / "pneumonia_model.pth"
IMG_SIZE = 224
THRESHOLD = 0.5  # 폐렴 확률이 이 값 이상이면 폐렴으로 판정


def build_model() -> nn.Module:
    """ResNet18, 출력 2칸 (0 정상, 1 폐렴). 가중치는 load() 에서 파일로 채운다 (인터넷에서 받지 않음)"""
    return models.resnet18(num_classes=2)


class PneumoniaPredictModel:
    def __init__(self, model_path: Path = MODEL_PATH, name: str = MODEL_NAME) -> None:
        self.model_path = model_path
        self.name = name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model: nn.Module | None = None
        # 학습 때와 같은 전처리 (해커톤 세션과 반드시 같아야 한다)
        self.transform = transforms.Compose(
            [
                transforms.Grayscale(num_output_channels=3),  # 흑백을 3채널로 복사 (ImageNet 사전학습 입력 형태)
                transforms.Resize((IMG_SIZE, IMG_SIZE)),  # 비율 무시하고 224로 (검은 띠 패딩 안 함)
                transforms.ToTensor(),  # 0~1 숫자 텐서
                transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),  # ImageNet 평균·표준편차
            ]
        )

    def load(self) -> None:
        """서버 켤 때 한 번만 부른다 (app/main.py lifespan). 요청마다 읽으면 느려진다."""
        model = build_model().to(self.device)
        # weights_only=True: 숫자(텐서)만 읽고 파일 안의 코드는 실행하지 않는다
        state_dict = torch.load(self.model_path, map_location=self.device, weights_only=True)
        model.load_state_dict(state_dict)
        model.eval()  # 학습 모드 끄기 (예측 전용)
        with torch.no_grad():  # 빈 사진으로 한 번 돌려 두기 (첫 요청만 느려지는 것 방지, 워밍업)
            model(torch.zeros(1, 3, IMG_SIZE, IMG_SIZE, device=self.device))
        self.model = model
        logger.info("폐렴 예측 모델 로드 완료: %s (%s)", self.name, self.device)

    def predict(self, image_path: str | Path) -> dict:
        """이미지 경로 → {"is_pneumonia": bool, "confidence": 0~1}
        confidence 는 판정한 쪽(정상 또는 폐렴)의 확률이다."""
        if self.model is None:
            raise RuntimeError("모델이 로드되지 않았습니다. 서버 시작 시 load()가 불렸는지 확인하세요.")
        image = Image.open(image_path).convert("L")
        x = self.transform(image).unsqueeze(0).to(self.device)  # (1, 3, 224, 224): 맨 앞 1 = 사진 1장
        with torch.no_grad():  # 예측만 하니까 기울기 계산 끄기 (빠르고 메모리 절약)
            prob_pneumonia = torch.softmax(self.model(x), dim=1)[0, 1].item()  # 두 칸 점수 → 확률, 1번 칸 = 폐렴
        is_pneumonia = prob_pneumonia >= THRESHOLD
        return {
            "is_pneumonia": is_pneumonia,
            "confidence": prob_pneumonia if is_pneumonia else 1 - prob_pneumonia,
        }


# 서버 전체가 함께 쓰는 모델 하나 (main.py 에서 load, 서비스에서 predict)
pneumonia_model = PneumoniaPredictModel()
