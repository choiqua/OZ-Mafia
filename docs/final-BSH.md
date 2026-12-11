# 🚀 프로젝트 과정 총 정리

## 1. Twam Rule 정의
원활한 팀 프로젝트 진행을 위한, 프로젝트의 완성도를 높이기 위해 포르젝트 첫 날 수립한 저희 팀만의 룰북입니다.

### ✅ 우리가 꼭 해야할 것
* **사전 일정 공유:** 부득이하게 불참할 경우, 개인 사정이 생길 경우, 전날까지는 팀원들에게 미리 공유
* **온라인 활동**이기 때문에 작업 시간에는 **카메라, 마이크, 화면 공유(터미널)**을 켜고 함께 집중하는 환경을 만듦
* **매주 월/수/금 정규 수업 종료 후 1시간**동안 다함께 모여 작업하며, 당일 과제는 미루지 않기로 약속
* **즉각적인 소통**을 통하여 모르는 부분이 있다면 숨기지 않고 바로바로 공유하고 질문 *(뒷북 금지!)*

### 🚫 절대 하지 말아야 할 것
* **독단적인 문제 해결 금지:** 혼자서 시간을 허비하지말고, 팀원들과 함께 고민하며 다같이 해결
* **소극적 참여 및 무응답 금지:** 수동적인 태도나 성의 없는 단답형은 금지
* **원활한 소통 방해 금지:** 작업 중 불필요한 혼잣말이나 팀원들의 집중을 흐트러뜨리는 겐세이 금지
* **상호 존증:** 기본적인 예의를 지키며 반말 사용 금지

---

## 2. 사용자 요구사항 정의
과제에서 주어진 서비스 기획 의도를 분석하여, 사용자에게 제공해야 할 핵십 기능과 시스템 운영 조건을 도출함

### 서비스 목표
* 사용자가 웹 인터페이스를 통해 데이터를 입력하면, 백엔드 및 AI 워커가 이를 비동기/동기 처리하여 분석 결과를 빠르고 직관적으로 제공하는 AI 웹 서비스 구축

### 📋 기능적 요구사항 (Functional Requirements)
*(※ 실제 구현하신 AI 서비스의 주제에 맞게 세부 내용을 수정해 주세요!)*

| ID | 구분 | 요구사항 명 | 상세 내용 | 우선순위 |
| :--- | :--- | :--- | :--- | :--- |
| **REQ-01** | 사용자 입력 | 데이터/프롬프트 입력 | 사용자는 웹 화면(또는 API)을 통해 분석할 텍스트, 이미지, 또는 데이터를 요청할 수 있다. | 상 |
| **REQ-02** | API 서버 | 요청 검증 및 전달 | FastAPI 서버는 사용자 입력값의 유효성을 검증하고, AI 추론 작업을 처리(또는 워커 큐에 전달)한다. | 상 |
| **REQ-03** | AI 워커 | AI 모델 추론 실행 | AI 워커는 전달받은 데이터를 기반으로 사전 학습된 AI 모델을 실행하여 예측/생성 결과를 도출한다. | 상 |
| **REQ-04** | 결과 조회 | 분석 결과 반환 및 확인 | 사용자는 처리 완료된 AI 분석 결과를 화면에서 직관적으로 확인할 수 있다. | 상 |
| **REQ-05** | 이력 관리 | 요청/결과 데이터 저장 | *(DB를 사용했다면 기재)* 사용자의 요청 내역과 AI 추론 결과를 데이터베이스에 저장하고 조회할 수 있다. | 중 |

### ⚙️ 비기능적 요구사항 (Non-Functional Requirements)
* **성능 및 안정성:** AI 모델 추론 시 메인 웹 서버(API)가 블로킹(멈춤)되지 않도록 워커 구조를 분리하거나 안정적인 응답을 보장한다.
* **확장성 및 배포 편의성:** 로컬과 서버 환경의 차이로 인한 오류를 방지하기 위해 Docker 및 Docker Compose를 활용하여 컨테이너 기반으로 배포한다.
* **협업 효율성:** 프론트엔드/백엔드/AI 파트 간 원활한 연동을 위해 명확한 REST API 명세서를 사전에 정의한다.

---

## 3. API 명세서 작성
**API 명세서:** 프론트엔드(화면)와 백엔드(서버)가 데이터를 주고받기 위해 사전에 약속한 `통신 규칙서(계약서)`

사용자 요구사항(`REQ-USER-001` ~ `009`)과 계층형 아키텍처(`apis` → `services` → `repositories` → `models`)를 기반으로 **User 및 Admin 도메인 REST API 명세서**를 작성했습니다. *(📄 상세 명세: [USER_API 설계 문서](./docs/USER_API.md))*

### 공통 규칙 및 보안 정책
* **Base URL:** `/api/v1` | **Data Format:** `application/json`
* **Swagger UI:** `http://localhost:8005/docs` (Authorize를 통한 JWT 인증 테스트 지원)
* **JWT 인증 정책 (`NFR-USER-001`):**
  * **Access Token (30분):** 로그인 응답 Body로 전달, 매 요청 헤더(`Authorization: Bearer ...`)에 포함
  * **Refresh Token (7일):** 탈취 방지를 위해 `HttpOnly`, `SameSite=Strict` 쿠키로 전달 (`POST /users/token/refresh`로 재발급)
* **권한 체계 (`REQ-USER-005`):** 가입 직후 기본값 `pending`(마이페이지 접근) → 관리자 승인 후 `staff`(흉부 X-ray 업무) / `admin`(회원 관리)
* **공통 에러 응답:** FastAPI 기본 형식(`{"detail": "메시지"}`) 및 상태 코드(`400`, `401`, `403`, `404`, `409`, `422`) 통일

### 📋 API 엔드포인트 목록 (User & Admin)

| 요구사항 ID | 기능 | Method | Endpoint | 인증 | 권한 |
| :--- | :--- | :---: | :--- | :---: | :---: |
| `REQ-USER-001` | 회원가입 | `POST` | `/api/v1/users/signup` | ✗ | - |
| `REQ-USER-002` | 로그인 | `POST` | `/api/v1/users/login` | ✗ | - |
| `NFR-USER-001` | 토큰 재발급 | `POST` | `/api/v1/users/token/refresh` | 쿠키 | - |
| `REQ-USER-003` | 로그아웃 | `POST` | `/api/v1/users/logout` | ✗ (쿠키 삭제) | - |
| `REQ-USER-006` | 내 정보 조회 | `GET` | `/api/v1/users/me` | ✓ | 전체 |
| `REQ-USER-007` | 내 정보 수정 (Partial) | `PATCH` | `/api/v1/users/me` | ✓ | 전체 |
| `REQ-USER-008` | 비밀번호 변경 | `PATCH` | `/api/v1/users/me/password` | ✓ | 전체 |
| `REQ-USER-009` | 회원 탈퇴 (Hard Delete) | `DELETE` | `/api/v1/users/me` | ✓ | 전체 |
| `REQ-USER-004` | 회원 목록 조회 (검색·필터) | `GET` | `/api/v1/admin/users` | ✓ | `admin` |
| `REQ-USER-005` | 회원 권한 변경 | `PATCH` | `/api/v1/admin/users/{user_id}/role` | ✓ | `admin` |

### 🔍 대표 API 입출력 예시 — 회원가입 (`POST /api/v1/users/signup`)
* **Request Body:** 이메일 형식, 비밀번호 규칙(8자 이상, 대/소문자·숫자·특수문자 포함), 휴대폰 번호(`01`로 시작하는 10~11자리) 검증 후 비밀번호는 `argon2`로 해싱 저장
  ```json
  {
    "email": "doctor@oz.com",
    "password": "Passw0rd!",
    "name": "홍길동",
    "department": "medical team",
    "gender": "M",
    "phone_number": "01012345678"
  }
---

## 4. Git & GitHub Branch 전략 구성

### Branch 전략의 필요성
* **독립적인 작업 공간 확보:** 여러 팀원이 서로의 코드에 영향을 주지 않고 동시에 기능 개발 가능
* **작업 추적 용이:** 기능·이슈 단위로 브랜치를 분리하여 변경 이력 파악이 쉬움
* **배포 안정성:** 버전 단위 관리를 통해 문제 발생 시 롤백이 용이

### 주요 브랜치 전략 비교 및 선택
2일차에 **Git Flow**와 **GitHub Flow**의 장단점을 각자 정리하고 학습한 뒤, 앞으로의 팀 프로젝트와 규모와 협업 방식에 맞는 전략을 사용
| 구분 | Git Flow | GitHub Flow |
| :--- | :--- | :--- |
| **핵심 브랜치** | `main`, `develop`, `feature/*`, `release/*`, `hotfix/*` | `main`, `feature/*` |
| **장점** | 역할이 명확하고 안정적이며 버전 관리에 유리 | 구조가 단순하고 배우기 쉬우며 PR 중심 리뷰 및 빠른 배포 가능 |
| **단점** | 브랜치가 많아 복잡하고 잦은 배포에는 무거움 | 동시 다중 버전 관리가 어렵고 테스트가 부실하면 위험 |
| **적합 환경** | 정해진 출시 일정이 있는 제품, 모바일 앱 | **웹 서비스, 소규모 팀 프로젝트, CI/CD 환경** |

> **6조 선택 전략: GitHub Flow**
> * 소규모 단위로 빠르게 AI 웹 서비스를 구현하고 피드백을 주고받기 위해 단순하고 직관적인 **GitHub Flow** 체택
> * **작업 흐름:** `main`에서 브랜치 생성 → 작업 및 커밋/Push → **Pull Request(PR) 생성 및 팀원 코드 리뷰** → 승인 후 `main` 병합 및 브랜치 삭제

---

## 5. 프로젝트 세팅

팀원 전원이 동일한 개발 환경과 패키지 버전에서 협업할 수 있도록 프로젝트 초기 환경을 구축했습니다.

### 🛠️ 기술 스택 및 패키지 관리 (`uv`)
* **Framework & Runtime:** Python, FastAPI, Uvicorn
* **Database & ORM:** MySQL, SQLAlchemy 2.0 (Async), `asyncmy`, Alembic
* **Security & Validation:** Pydantic (`EmailStr`), `argon2` (비밀번호 해싱), JWT (`HS256`)
* **Package Manager:** `uv` (`pyproject.toml` 및 `uv.lock`을 통해 하위 패키지 버전까지 동일하게 동기화)

### 📁 계층형 디렉터리 구조 설계
"한 파일이 한 가지 일만 하도록" 책임을 분리한 계층형 아키텍처를 적용했습니다.
```text
app/
├── main.py                  # FastAPI 앱 진입점 및 라우터 등록
├── core/                    # 앱 전역 설정 및 공통 인프라
│   ├── config.py            # .env 환경변수 로드 (DB 접속 정보, SECRET_KEY 등)
│   ├── security.py          # argon2 비밀번호 해싱, JWT 발급 및 검증
│   └── db/
│       ├── databases.py     # 비동기 엔진(create_async_engine), 세션(get_db), Base 설정
│       └── models.py        # 공통 Mixin (TimestampMixin 등)
├── models/                  # SQLAlchemy ORM 테이블 정의 (users, patients, medical_records, xray_images, ai_analysis_results)
├── schemas/                 # Pydantic 입출력 스키마 및 유효성 검증 (Request/Response)
├── repositories/            # DB CRUD 쿼리 전담 계층
├── services/                # 비즈니스 로직 및 예외/권한 검증 계층
├── apis/                    # HTTP 라우터 엔드포인트 (/api/v1/users, /api/v1/admin) 및 의존성(deps.py)
└── dev/                     # 개발용 테스트 유저 생성 스크립트 (create_test_user.py)
```
---

## 6. API 및 AI 워커 코드 작성 후 Branch 전략을 통한 코드 병합

사전에 정의한 API 명세서와 계층형 아키텍처에 따라 팀원별로 기능을 분담하여 개발하고, 수립한 Git 브랜치 전략을 통해 안전하게 코드를 병합했습니다.

### 👥 파트별 기능 구현 및 담당 분배
충돌을 최소화하기 위해 도메인과 계층 단위로 역할을 명확히 나누어 병렬 개발을 진행했습니다.

| 담당자 | 담당 기능 | 주요 구현 내용 및 작업 파일 |
| :--- | :--- | :--- |
| **정재영 (JJY)** | 공통 인프라 · 인증/토큰 관리 · 관리자 기능 · 통합 | `core/security.py`(argon2 해싱, JWT 발급/검증), `apis/deps.py`(인증/권한 의존성), 토큰 재발급·로그아웃·비밀번호 변경, `apis/admin.py`·`repositories/user_repository.py`(회원 목록 검색·필터링 조회 및 `role` 권한 변경), 최종 코드 통합 |
| **배성현 (BSH)** | 회원가입 · 로그인 · 입력값 검증 | `schemas/users.py`(이메일·비밀번호·휴대폰 정규식 검증), `services/user_service.py`, `apis/users.py`(회원가입 및 JWT 쿠키 발급) |
| **이예지 (LYJ)** | 마이페이지 조회 · 회원 탈퇴 | `apis/users.py`, `services/user_service.py`(내 정보 조회 및 하드 삭제 처리) |
| **서준식 (SJS)** | 마이페이지 정보 수정 | `apis/users.py`, `services/user_service.py`(부서 및 휴대폰 번호 Partial 수정) |

*(※ 추후 도메인 확장 시 흉부 X-ray 업로드 API 및 AI 워커 추론 파이프라인도 동일한 계층 구조로 연결하여 확장)*

---

### 🔀 Branch 전략 기반 코드 병합 프로세스

1. **작업 브랜치 분기 (Branching)**
   * 기본 브랜치(`main`) 및 일차별 통합 브랜치(`day05`)에서 각자 맡은 기능 단위로 작업 브랜치를 생성하여 독립된 환경에서 코드를 작성했습니다.
   * *예시:* `feature/signup-login`, `feature/jwt-auth`, `feature/admin-users`, `feature/user-mypage`

2. **로컬 테스트 및 검증 (Swagger UI & DB 확인)**
   * 작업 완료 후 `http://localhost:8005/docs` (Swagger UI)에서 실제 요청/응답 스키마, 상태 코드(`200`, `201`, `401`, `403`, `409`, `422`), `HttpOnly` 쿠키 발급 여부를 직접 테스트한 뒤 커밋했습니다.

3. **Pull Request(PR) 생성 및 코드 리뷰**
   * 기능 구현이 완료되면 통합 브랜치(`day05` → `main`)를 대상으로 PR을 생성하고, 팀원 간 코드 리뷰를 통해 컨벤션 준수 여부와 계층 간 책임 분리(`apis` ↔ `services` ↔ `repositories`)를 점검했습니다.

4. **충돌(Conflict) 해결 및 최종 병합 (Merge)**
   * 여러 팀원이 동시에 수정하는 공통 라우터(`apis/users.py`, `main.py`)와 스키마(`schemas/users.py`) 파일에서 발생한 병합 충돌은 코어 타임에 화면 공유를 통해 함께 검토·해결한 후 `main` 브랜치에 최종 병합했습니다.

---

## 7. 아키텍처 설계 및 적용

유지보수성과 확장성을 높이기 위해 **시스템 전체 구조(인프라/서비스 흐름)**와 **백엔드 내부 계층형 아키텍처(Layered Architecture)**를 분리하여 설계하고 적용했습니다.

### 🏗️ 1) 전체 시스템 아키텍처 (System Architecture)
클라이언트의 요청 처리, 데이터 영속성 관리, 그리고 무거운 AI 모델 추론 작업이 서로 간섭하지 않도록 역할을 분리한 구조입니다.

* **Client (Swagger UI / Web):** REST API를 통해 인증, 환자·진료 기록 관리, 흉부 X-ray 이미지 업로드 및 판독 결과 조회 요청
* **API Server (FastAPI, Port `8005`):** 비동기(`async/await`) 기반 요청 수신, Pydantic 유효성 검증, JWT 인증/인가 처리 및 비즈니스 로직 수행
* **Database (MySQL + `asyncmy`):** `users`, `patients`, `medical_records`, `xray_images`, `ai_analysis_results` 5개 핵심 테이블을 비동기 세션 풀로 관리
* **AI Worker (확장 파이프라인):** X-ray 이미지 분석처럼 연산 시간이 긴 AI 추론 작업을 메인 API 서버와 분리하여 백그라운드에서 처리하도록 설계 *(API 서버 블로킹 방지)*

---

### 🧩 2) 백엔드 계층형 아키텍처 (Layered Architecture)
**"한 파일이 한 가지 일만 하도록"** 책임을 엄격히 분리하여, 특정 계층의 수정이 다른 계층에 미치는 영향을 최소화했습니다.

* **단방향 의존성 원칙:** `apis` → `services` → `repositories` → `models` 순서로만 호출하며, 최하단 `core`는 다른 계층을 참조하지 않는 공통 인프라로 유지

| 계층 (Directory) | 핵심 책임 | 우리 프로젝트 적용 내용 |
| :--- | :--- | :--- |
| **`apis/`** | HTTP 요청 수신 및 응답 반환 (출입구) | `/api/v1/users/*`, `/api/v1/admin/*` 라우터 분리 및 `deps.py`를 통한 토큰/권한 의존성 주입 |
| **`schemas/`** | 입출력 데이터 규격 및 검증 (검문소) | Pydantic 기반 `UserCreate`, `UserResponse` 정의 (이메일·비밀번호·휴대폰 검증 및 민감 정보 노출 차단) |
| **`services/`** | 핵심 비즈니스 규칙 판단 및 가공 | 이메일/휴대폰 중복 체크, `argon2` 비밀번호 해싱, JWT Access/Refresh 토큰 발급 및 검증 로직 |
| **`repositories/`** | 데이터베이스 CRUD 쿼리 전담 | SQLAlchemy 비동기 세션을 활용한 `users` 등 테이블 조회·생성·수정·삭제 쿼리 캡슐화 |
| **`models/`** | 데이터베이스 테이블 구조 정의 | ERD 기반 5개 테이블 ORM 매핑 (`users`, `patients`, `medical_records`, `xray_images`, `ai_analysis_results`) |
| **`core/`** | 전역 설정 및 공통 인프라 도구 | `.env` 설정 로드(`config.py`), 비동기 DB 엔진/세션(`databases.py`), 보안 유틸(`security.py`) |

---

### 🔄 3) 데이터 처리 흐름 예시 (회원가입 & 로그인 요청 시)
```text
[Client] ──(JSON 요청)──▶ [apis: 라우터 수신]
                                │
                                ▼
                       [schemas: 데이터 형식 검증]
                                │
                                ▼
                 [services: 중복 확인 · argon2 해싱 · JWT 생성]
                                │
                                ▼
                   [repositories: SQLAlchemy 비동기 쿼리]
                                │
                                ▼
                     [models / MySQL: DB 저장 및 조회]
                                │
                                ▼
         [schemas → apis: 민감 정보 제외 후 JSON / 쿠키 응답]
```

---

## 8. 도커 인프라 관련 파일 작성

팀원 간 운영체제(macOS, Windows 등) 차이로 인한 패키지·DB 환경 불일치를 방지하고, 서비스 구성 요소(API 서버, MySQL 데이터베이스 등)를 컨테이너 단위로 일관되게 실행하기 위해 **Docker** 및 **Docker Compose** 환경을 구성했습니다.

### 🐳 1) 주요 인프라 파일 구성

| 파일명 | 역할 및 주요 설정 내용 |
| :--- | :--- |
| **`Dockerfile`** | Python 기반 FastAPI 애플리케이션 실행 이미지를 빌드하는 명세서 (`uv`를 이용한 `pyproject.toml` · `uv.lock` 의존성 설치 및 Uvicorn 서버 구동) |
| **`docker-compose.yml`** | 다중 컨테이너(FastAPI 백엔드, MySQL DB 등)의 네트워크, 포트 매핑, 볼륨, 환경변수(`.env`)를 한 번에 정의하고 통합 실행하는 오케스트레이션 설정 파일 |
| **`.env` / `.env.example`** | DB 접속 정보(`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`) 및 JWT 비밀키(`SECRET_KEY`) 등 민감 정보를 코드에서 분리해 컨테이너에 주입 |
| **`.dockerignore`** | 컨테이너 이미지 빌드 시 불필요한 파일(`.venv`, `__pycache__`, `.git`, `.env` 등)이 포함되지 않도록 제외하여 빌드 속도 및 보안 강화 |

---

### ⚙️ 2) Docker Compose 서비스 구성 및 특징

* **Database (`mysql` 서비스)**
  * 프로젝트 전용 데이터베이스(`ai_health`)를 컨테이너로 구동하며, 컨테이너 재시작 시에도 데이터가 유지되도록 **볼륨(Volume) 마운트**를 적용했습니다.
  * 초기 개발 단계에서는 `docker compose up -d mysql`로 DB 컨테이너를 먼저 구동한 뒤, 로컬 환경에서 Alembic 마이그레이션(`uv run alembic upgrade head`)을 수행하여 테이블 구조를 동기화했습니다.
* **API Server (`api` 서비스)**
  * 호스트 포트와 컨테이너 내부 포트를 매핑(예: `8005:8000` 또는 `8000:8000`)하여 외부 및 Swagger UI(`http://localhost:8005/docs`)에서 API 서버에 접근할 수 있도록 구성했습니다.
  * `depends_on` 및 환경변수 설정을 통해 컨테이너 간 내부 네트워크로 MySQL(`asyncmy`)과 연동되도록 연결했습니다.

---

### 🚀 3) 주요 실행 및 관리 명령어

```bash
# 1. 환경변수 파일 준비
cp .env.example .env

# 2. 데이터베이스 컨테이너 단독 백그라운드 실행 (초기 세팅 및 마이그레이션 시)
docker compose up -d mysql

# 3. 전체 서비스 이미지 빌드 및 컨테이너 통합 실행
docker compose up -d --build

# 4. 실행 중인 컨테이너 상태 및 로그 확인
docker compose ps
docker compose logs -f

# 5. 컨테이너 중지 및 리소스 정리
docker compose down