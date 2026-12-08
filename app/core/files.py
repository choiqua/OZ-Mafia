# ===== [JJY] X-ray 이미지 파일 저장·삭제 (완성) =====
# 요구사항: 이미지는 "서버가 실행되는 환경의 로컬 저장소"에 저장 → 프로젝트 안 media/xray-images/
# DB에는 파일이 아니라 주소(/media/xray-images/파일이름)만 저장한다.
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # 프로젝트 폴더 (main.py 의 BASE_DIR 과 같음)
MEDIA_DIR = BASE_DIR / "media"
XRAY_DIR = MEDIA_DIR / "xray-images"
XRAY_URL_PREFIX = "/media/xray-images/"

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


async def save_xray_image(upload: UploadFile) -> str:
    """업로드된 X-ray 를 디스크에 저장하고, DB에 넣을 주소(image_url)를 돌려준다.
    허용되지 않는 확장자면 400."""
    ext = Path(upload.filename or "").suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"허용되지 않는 이미지 형식입니다. ({', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))} 만 가능)",
        )
    XRAY_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"  # 원래 이름 대신 겹치지 않는 이름 (환자 이름이 파일명에 남지 않게)
    (XRAY_DIR / filename).write_bytes(await upload.read())
    return XRAY_URL_PREFIX + filename


def delete_media_file(image_url: str) -> None:
    """DB에 저장된 주소로 실제 파일을 지운다. 이미 없으면 조용히 넘어간다."""
    if not image_url.startswith(XRAY_URL_PREFIX):
        return
    path = XRAY_DIR / Path(image_url).name  # 파일 이름만 꺼내서 media 밖으로 나가는 경로를 막는다
    path.unlink(missing_ok=True)


def xray_path_from_url(image_url: str) -> Path:
    """[day07] DB의 주소(/media/xray-images/파일이름) → 서버 디스크의 실제 파일 경로.
    파일 이름만 꺼내 쓰므로 주소에 ../ 가 섞여 있어도 xray-images 폴더 밖으로 나가지 않는다."""
    return XRAY_DIR / Path(image_url).name
