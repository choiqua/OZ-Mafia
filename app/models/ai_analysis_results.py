# ===== [BSH] ai_analysis_results 테이블 — 배성현 =====
# ERD: https://dbdiagram.io/d/ai_health_assignment-69d5f55f808962968443c041
# 작성법: docs/3일차_프로젝트_뜯어보기.md 4번 섹션 (Base, Mixin, Mapped, ForeignKey, relationship)
# ⚠️ alembic 명령어(revision, upgrade)는 치지 않기. 마이그레이션은 조장이 한 번에 실행

# from sqlalchemy import String, ForeignKey
# from sqlalchemy.orm import Mapped, mapped_column, relationship
# from app.core.db.databases import Base
# from app.core.db.models import UUIDMixin, TimestampMixin


# class AIAnalysisResult(Base, ...):
#     __tablename__ = "ai_analysis_results"
