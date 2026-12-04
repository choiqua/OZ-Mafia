# alembic(env.py의 `from app import models`)이 모델을 찾을 수 있도록 전부 import
from app.models.ai_analysis_results import AIAnalysisResult
from app.models.medical_records import MedicalRecord
from app.models.patients import Patient
from app.models.users import User
from app.models.xray_images import XrayImage

__all__ = ["User", "Patient", "MedicalRecord", "XrayImage", "AIAnalysisResult"]
