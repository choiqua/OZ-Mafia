# 4일차 DB 모델 작성 및 마이그레이션

> OZ-Mafia 조 · ERD: [dbdiagram](https://dbdiagram.io/d/ai_health_assignment-69d5f55f808962968443c041)

## 담당 (4일차 `day04`에서 진행)

| 모델 파일 | 테이블 | 담당 |
|---|---|---|
| `app/models/users.py` | `users` | 정재영 (JJY) |
| `app/models/patients.py` | `patients` | 조연주 (JYJ) |
| `app/models/medical_records.py` | `medical_records` | 서준식 (SJS) |
| `app/models/xray_images.py` | `xray_images` | 이예지 (LYJ) |
| `app/models/ai_analysis_results.py` | `ai_analysis_results` | 배성현 (BSH) |

- 각자 `day04-이니셜` 브랜치에서 자기 모델 파일 작성 → push → PR (`into day04`)
- PR 설명란에 **내가 정한 컬럼 2개를 골라 왜 그 타입·제약으로 했는지 한 줄씩** 쓰기
- `app/models/__init__.py` 정리와 **마이그레이션 생성·실행은 조장 1명만** (여러 명이 돌리면 마이그레이션 순서가 갈라짐)
- main에는 조장이 ERD와 대조해 검증한 최종본을 merge (각자 작성한 기록은 PR에 남음)

## 사용한 데이터베이스

**MySQL 8.0 (Docker 컨테이너)**

- 템플릿이 이미 MySQL 기준으로 짜여 있다. `app/core/db/databases.py`가 `mysql+asyncmy://` 주소로 접속하고, `docker-compose.yml`에 `mysql:8.0` 서비스가 들어 있다.
- 조원 PC가 M1 맥, 인텔 맥, 윈도우로 섞여 있어서 DB를 각자 설치하면 버전과 설정이 달라진다. Docker로 띄우면 모두 같은 MySQL을 쓴다.
- 접속 정보는 `.env.example`을 복사한 `.env`에서 읽는다. `.env`는 커밋하지 않는다.

## 모델 파일

| 파일 | 클래스 | 테이블 |
|---|---|---|
| `app/models/enums.py` | `Gender`, `Role`, `Department` | (Enum 타입 모음) |
| `app/models/users.py` | `User` | `users` |
| `app/models/patients.py` | `Patient` | `patients` |
| `app/models/medical_records.py` | `MedicalRecord` | `medical_records` |
| `app/models/xray_images.py` | `XrayImage` | `xray_images` |
| `app/models/ai_analysis_results.py` | `AIAnalysisResult` | `ai_analysis_results` |

`alembic/env.py`가 `from app import models`로 모델을 불러오기 때문에 `app/models/__init__.py`에서 다섯 모델을 모두 import 했다. 여기서 빠진 모델은 autogenerate가 보지 못해 테이블이 생기지 않는다.

### ERD에서 고친 곳 2군데 (`xray_images.uploader_id`)

ERD 그대로 만들면 MySQL이 외래키를 만들지 못하고 `errno 150`으로 실패한다.

| | ERD 원본 | 수정 | 이유 |
|---|---|---|---|
| 타입 | `bigint` | `Integer` | 참조 대상 `users.id`가 `integer`다. 외래키는 양쪽 타입이 같아야 한다. |
| NULL | `not null` | `nullable=True` | `ON DELETE SET NULL`은 유저가 지워지면 이 칸을 NULL로 바꾼다. NOT NULL이면 바꿀 수 없어 충돌한다. |

나머지 외래키(`patient_id`, `record_id`)는 ERD대로 `ON DELETE CASCADE`라서 환자나 진료기록을 지우면 딸린 기록이 같이 지워진다.

## 마이그레이션 과정

```bash
# 1. MySQL 컨테이너 실행 (FastAPI 컨테이너는 아직 Dockerfile이 비어 있어 DB만 띄움)
cp .env.example .env
docker compose up -d mysql
docker compose ps            # mysql ... (healthy)

# 2. 모델을 보고 마이그레이션 파일 자동 생성
uv run alembic revision --autogenerate -m "create initial tables"
# Generating .../alembic/versions/7dcc3ba309da_create_initial_tables.py ... done

# 3. DB에 반영
uv run alembic upgrade head
# Running upgrade  -> 7dcc3ba309da, create initial tables

# 4. 확인
uv run alembic current
# 7dcc3ba309da (head)
```

```sql
-- 컨테이너 안 MySQL에서 확인
SHOW TABLES;
-- ai_analysis_results / alembic_version / medical_records / patients / users / xray_images
```

`alembic_version`은 alembic이 "어디까지 적용했는지"를 기록하는 테이블이라 같이 생긴다.

> 마이그레이션은 조장 1명만 실행했다. 여러 명이 각자 `revision`을 만들면 head가 여러 개로 갈라져 `upgrade`가 막힌다.

## DB Viewer로 확인한 스키마

DBeaver로 Docker MySQL(`localhost:3306`, DB `ai_health`)에 접속해 확인했다.

### 테이블 목록

![ai_health 테이블 목록](image/day04_db_tables.png)

### ER 다이어그램

![ai_health ER 다이어그램](image/day04_db_erd.png)

- `patients` → `medical_records` → `xray_images`, `ai_analysis_results` 순서로 1:N 관계가 이어진다.
- `users` → `xray_images`는 업로더 관계다(`uploader_id`, 유저 삭제 시 NULL).
