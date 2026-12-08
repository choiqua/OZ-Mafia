import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from starlette.staticfiles import StaticFiles
from starlette.responses import FileResponse

from app.apis.practice_apis import router as practice_router
from app.apis.users import router as users_router
from app.apis.admin import router as admin_router
from app.apis.medical_records import router as medical_records_router
from app.apis.patients import router as patients_router
from worker.model import pneumonia_model


# [day07] 서버가 켜질 때 폐렴 예측 모델을 한 번만 메모리에 올린다 (요청마다 읽으면 느려짐)
# 모델 파일이 없거나 깨졌으면 여기서 에러가 나고 서버가 켜지지 않는다 → 문제를 바로 알 수 있다
@asynccontextmanager
async def lifespan(app: FastAPI):
    pneumonia_model.load()
    yield


# displayRequestDuration: Swagger 에서 요청마다 걸린 시간(ms)을 보여 준다 → 비기능 요구사항 "3초 이내" 확인용
app = FastAPI(lifespan=lifespan, swagger_ui_parameters={"displayRequestDuration": True})

# API 라우터는 맨 아래 catch_all("/{path:path}")보다 먼저 등록해야 함
app.include_router(practice_router)
app.include_router(users_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(patients_router, prefix="/api/v1")
app.include_router(medical_records_router, prefix="/api/v1")

BASE_DIR = Path(__file__).resolve().parent.parent

# 만약 static, media 폴더가 존재하지 않으면 생성
if not (BASE_DIR / "static").exists():
    os.mkdir(BASE_DIR / "static")
if not (BASE_DIR / "media").exists():
    os.mkdir(BASE_DIR / "media")

# 'static' 폴더를 '/static' 경로로 마운트 (CSS, JS 파일 서빙용)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
# 'media' 폴더를 '/media' 경로로 마운트 (사용자 업로드 파일 서빙용)
app.mount("/media", StaticFiles(directory=BASE_DIR / "media"), name="media")


@app.get(path="/healthcheck", status_code=200, include_in_schema=False)
async def healthcheck():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/{path:path}", include_in_schema=False)
async def catch_all(path: str):
    # API나 정적 파일 경로는 제외 (FastAPI가 먼저 매칭하지 못한 경우에만 실행됨)
    if (
        path.startswith("api/v1")
        or path.startswith("static/")
        or path.startswith("media/")
    ):
        from fastapi import HTTPException

        raise HTTPException(status_code=404)
    return FileResponse(BASE_DIR / "static" / "index.html")
