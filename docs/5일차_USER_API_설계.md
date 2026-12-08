# 5일차 USER API 설계

> OZ-Mafia 조 · 작업 브랜치 `day05` · 요구사항: 5일차 User 사용자 요구사항 정의서 (1)
> 구현 담당은 [8. 담당 분배](#8-담당-분배)에 정리

## 1. 공통 규칙

| 항목 | 내용 |
|---|---|
| Base URL | `/api/v1` |
| 데이터 형식 | 요청·응답 모두 `application/json` |
| 인증 방식 | `Authorization: Bearer {access_token}` 헤더 (회원가입·로그인·토큰 재발급·로그아웃 제외) |
| 문서 / 테스트 | Swagger UI `http://localhost:8005/docs` → 오른쪽 위 **Authorize**에 access token 붙여 넣기 |

### 1.1 JWT 정책 (NFR-USER-001)

| 토큰 | 만료 | 전달 방법 | 이유 |
|---|---|---|---|
| Access Token | 30분 | 로그인 응답 body | 매 요청 헤더에 실어 보냄 |
| Refresh Token | 7일 | `Set-Cookie: refresh_token=...; HttpOnly; SameSite=Strict; Path=/api/v1/users` | 자바스크립트가 읽을 수 없어야 탈취 위험이 줄어듦 (요구사항) |

- **Payload**: 식별 정보는 `user_id` 하나만 넣는다. 그 밖에는 JWT 표준 만료 시각 `exp`와, 토큰 종류를 구분하는 `type`(`access` / `refresh`)만 넣는다.
  `type`이 없으면 7일짜리 refresh token을 access token 자리에 넣어도 통과돼 버린다.
- 서명 알고리즘 `HS256`, 비밀키는 `.env`의 `SECRET_KEY` (커밋 금지)
- Access 만료 → `POST /users/token/refresh`로 재발급. Refresh까지 만료 → `401` → 프론트가 로그인 페이지로 보냄

### 1.2 권한 (REQ-USER-005)

| 권한 | 값 | 접근 범위 |
|---|---|---|
| 대기자 | `pending` | 마이페이지(`/users/me*`)만. 가입 직후 기본값 |
| 스태프 | `staff` | 흉부 X-ray 관련 읽기·쓰기·수정 (다음 과제) |
| 어드민 | `admin` | 전체 데이터 + 회원관리(`/admin/*`) |

### 1.3 값 목록 (Enum)

| 항목 | API 값 | 화면 표시 |
|---|---|---|
| department | `medical team` / `developer` / `researcher` | 의료 / 개발 / 연구 |
| gender | `M` / `F` | 남 / 여 |
| role | `pending` / `staff` / `admin` | 대기자 / 스태프 / 어드민 |

### 1.4 입력값 검증

| 항목 | 규칙 | 실패 시 |
|---|---|---|
| email | 이메일 형식 (`EmailStr`) | 422 |
| password | 8자 이상, 영문 대문자·소문자·숫자·특수문자 각 1개 이상 | 422 |
| name | 1~20자 | 422 |
| phone_number | 숫자만 10~11자리, `01`로 시작 (예: `01012345678`) | 422 |

### 1.5 공통 에러 응답

FastAPI 기본 형식 `{"detail": "메시지"}`을 그대로 쓴다.

| 코드 | 언제 |
|---|---|
| 400 | 요청은 맞지만 처리할 수 없음 (기존 비밀번호 불일치 등) |
| 401 | 토큰이 없음·만료·위조, 로그인 정보 불일치 |
| 403 | 로그인은 했지만 권한 부족 (대기자·스태프가 관리자 API 호출) |
| 404 | 대상 회원 없음 |
| 409 | 이메일·휴대폰 번호 중복 |
| 422 | 입력값 형식 오류 (Pydantic 검증) |

---

## 2. API 목록

| ID | 기능 | Method | Endpoint | 인증 | 권한 |
|---|---|---|---|---|---|
| REQ-USER-001 | 회원가입 | POST | `/api/v1/users/signup` | ✗ | - |
| REQ-USER-002 | 로그인 | POST | `/api/v1/users/login` | ✗ | - |
| NFR-USER-001 | 토큰 재발급 | POST | `/api/v1/users/token/refresh` | 쿠키 | - |
| REQ-USER-003 | 로그아웃 | POST | `/api/v1/users/logout` | ✗ (쿠키 삭제) | - |
| REQ-USER-006 | 내 정보 조회 | GET | `/api/v1/users/me` | ✓ | 전체 |
| REQ-USER-007 | 내 정보 수정 | PATCH | `/api/v1/users/me` | ✓ | 전체 |
| REQ-USER-008 | 비밀번호 변경 | PATCH | `/api/v1/users/me/password` | ✓ | 전체 |
| REQ-USER-009 | 회원 탈퇴 | DELETE | `/api/v1/users/me` | ✓ | 전체 |
| REQ-USER-004 | 회원 목록 조회 | GET | `/api/v1/admin/users` | ✓ | admin |
| REQ-USER-005 | 회원 권한 변경 | PATCH | `/api/v1/admin/users/{user_id}/role` | ✓ | admin |

---

## 3. 인증 API

### 3.1 회원가입 (REQ-USER-001)
`POST /api/v1/users/signup`

**Request Body**

| 필드 | 타입 | 필수 | 예시 |
|---|---|---|---|
| email | string | Y | `doctor@oz.com` |
| password | string | Y | `Passw0rd!` |
| name | string | Y | `홍길동` |
| department | string (enum) | Y | `medical team` |
| gender | string (enum) | Y | `M` |
| phone_number | string | Y | `01012345678` |

**Response `201 Created`**
```json
{
  "id": 1,
  "email": "doctor@oz.com",
  "name": "홍길동",
  "department": "medical team",
  "gender": "M",
  "phone_number": "01012345678",
  "role": "pending"
}
```
- 권한은 요청으로 받지 않는다. 항상 `pending`으로 시작하고 관리자가 올려 준다.
- 비밀번호는 argon2로 해시해서 저장하고, 응답에는 절대 넣지 않는다.

**Errors**: `409` 이미 가입된 이메일 / 이미 등록된 휴대폰 번호, `422` 형식 오류

### 3.2 로그인 (REQ-USER-002)
`POST /api/v1/users/login`

**Request Body**
```json
{ "email": "doctor@oz.com", "password": "Passw0rd!" }
```

**Response `200 OK`**
```json
{ "access_token": "eyJhbGciOi...", "token_type": "bearer" }
```
**Response Header**: `Set-Cookie: refresh_token=eyJ...; HttpOnly; Max-Age=604800; Path=/api/v1/users; SameSite=strict`

**Errors**: `401` 이메일 또는 비밀번호가 올바르지 않음 (어느 쪽이 틀렸는지 알려 주지 않는다. 가입된 이메일인지 떠보는 공격을 막기 위해서)

### 3.3 토큰 재발급 (NFR-USER-001)
`POST /api/v1/users/token/refresh`

- Request: body 없음. 브라우저가 `refresh_token` 쿠키를 자동으로 보냄
- **Response `200 OK`**: `{ "access_token": "eyJ...", "token_type": "bearer" }`
- **Errors**: `401` 쿠키 없음 / 만료 / 위조 / 탈퇴한 회원 → 프론트는 로그인 페이지로

### 3.4 로그아웃 (REQ-USER-003)
`POST /api/v1/users/logout`

- **Response `200 OK`**: `{ "message": "로그아웃되었습니다." }` + refresh_token 쿠키 삭제
- access token이 이미 만료된 상태에서도 로그아웃은 돼야 하므로 인증을 요구하지 않는다.
- access token은 서버가 따로 지우지 않는다(무상태). 프론트가 들고 있던 access token을 버리고 로그인 페이지로 이동한다.

---

## 4. 마이페이지 API (로그인 유저 전체)

### 4.1 내 정보 조회 (REQ-USER-006)
`GET /api/v1/users/me`

**Response `200 OK`**
```json
{
  "id": 1,
  "email": "doctor@oz.com",
  "name": "홍길동",
  "department": "medical team",
  "gender": "M",
  "phone_number": "01012345678",
  "role": "pending"
}
```
**Errors**: `401`

### 4.2 내 정보 수정 (REQ-USER-007)
`PATCH /api/v1/users/me`

**Request Body** (보낸 항목만 수정, Partial)

| 필드 | 타입 | 필수 | 예시 |
|---|---|---|---|
| department | string (enum) | N | `researcher` |
| phone_number | string | N | `01098765432` |

**Response `200 OK`**: 수정된 내 정보 (4.1과 같은 형식)

**Errors**: `401`, `409` 다른 회원이 쓰는 휴대폰 번호, `422`

### 4.3 비밀번호 변경 (REQ-USER-008)
`PATCH /api/v1/users/me/password`

**Request Body**
```json
{ "current_password": "Passw0rd!", "new_password": "N3wPassw0rd!" }
```
**Response `200 OK`**: `{ "message": "비밀번호가 변경되었습니다." }`

**Errors**: `400` 기존 비밀번호 불일치, `401`, `422` 새 비밀번호 규칙 위반

### 4.4 회원 탈퇴 (REQ-USER-009)
`DELETE /api/v1/users/me`

**Response `204 No Content`** (body 없음) + refresh_token 쿠키 삭제

- DB에서 `users` 행을 **즉시 하드 삭제**한다 (soft delete 아님).
- 이 회원이 올린 X-ray 이미지는 환자의 진료 기록이라 지우지 않는다. `xray_images.uploader_id`만 DB의 `ON DELETE SET NULL`로 비워진다.

---

## 5. 관리자 API (admin 전용)

### 5.1 회원 목록 조회 (REQ-USER-004)
`GET /api/v1/admin/users`

**Query Parameters**

| 이름 | 타입 | 필수 | 설명 | 예시 |
|---|---|---|---|---|
| search | string | N | 이메일 **또는** 이름에 포함된 글자로 검색 | `홍` |
| department | string (enum) | N | 부서 필터 (드롭다운) | `medical team` |

- 둘 다 보내면 AND 조건 (검색어에 맞으면서 해당 부서)
- 정렬: 가입 순 (`id` 오름차순)

**Response `200 OK`**
```json
[
  {
    "id": 1,
    "email": "doctor@oz.com",
    "name": "홍길동",
    "department": "medical team",
    "gender": "M",
    "phone_number": "01012345678",
    "role": "pending",
    "is_active": true
  }
]
```
- 요구사항 항목(고유 ID·이메일·이름·부서·성별·휴대폰·활성화 여부)에 `role`을 더했다. 바로 옆 기능이 권한 변경이라 현재 권한이 보여야 하기 때문이다.

**Errors**: `401`, `403` 관리자 아님

### 5.2 회원 권한 변경 (REQ-USER-005)
`PATCH /api/v1/admin/users/{user_id}/role`

**Request Body**
```json
{ "role": "staff" }
```
**Response `200 OK`**: 변경된 회원 정보 (5.1의 항목 하나와 같은 형식)

**Errors**: `401`, `403`, `404` 없는 회원, `422` 없는 권한 값

---

## 6. 비기능 요구사항 대응

| ID | 내용 | 대응 |
|---|---|---|
| NFR-USER-001 | JWT 인증/인가 | 1.1 참고. access 30분 / refresh 7일 HttpOnly 쿠키 / payload는 user_id만 |
| NFR-USER-002 | 비밀번호 마스킹 + 보기 아이콘 | 프론트(`<input type="password">` + 보기 토글) 담당. 서버는 비밀번호를 응답·로그에 남기지 않음 |
| NFR-USER-003 | 3초 이내 응답 | 비동기 DB 세션(`asyncmy`), `email`·`phone_number` UNIQUE 인덱스로 조회. 목록 조회는 다음 단계에서 페이지네이션 고려 |

## 7. 코드 구조

요청 하나가 지나가는 순서: `apis`(받기) → `services`(규칙 판단) → `repositories`(DB 읽기·쓰기) → `models`(테이블)

| 파일 | 하는 일 |
|---|---|
| `app/core/security.py` | 비밀번호 해시(argon2), JWT 발급·검증 |
| `app/apis/deps.py` | `get_current_user`(토큰 → 유저), `get_current_admin`(admin 아니면 403) |
| `app/schemas/users.py` | 요청·응답 모양과 검증 (Pydantic) |
| `app/repositories/user_repository.py` | users 테이블 쿼리 |
| `app/services/user_service.py` | 중복 확인, 비밀번호 확인 같은 규칙 |
| `app/apis/users.py` | `/api/v1/users/*` 라우터 |
| `app/apis/admin.py` | `/api/v1/admin/*` 라우터 |
| `app/dev/create_test_user.py` | 테스트용 유저 생성 + access token 출력 (개발 전용) |

## 8. 담당 분배

| 담당 | 기능 | 주 작업 파일 |
|---|---|---|
| 정재영 (JJY) | 공통 뼈대(security·deps·repository·main), 토큰 재발급, 로그아웃, 비밀번호 변경, 최종 통합 | `core/security.py`, `apis/deps.py`, `apis/users.py` |
| 배성현 (BSH) | 회원가입 + 로그인, 비밀번호·휴대폰 검증 규칙 | `schemas/users.py`, `services/user_service.py`, `apis/users.py` |
| 조연주 (JYJ) | 관리자 회원 목록(검색·필터) + 권한 변경 | `apis/admin.py`, `repositories/user_repository.py` |
| 이예지 (LYJ) | 내 정보 조회 + 회원 탈퇴 | `apis/users.py`, `services/user_service.py` |
| 서준식 (SJS) | 내 정보 수정 (Partial) | `apis/users.py`, `services/user_service.py` |
