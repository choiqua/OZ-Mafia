# 6일차 환자관리 · 진료기록 API 설계

> OZ-Mafia 조 · 작업 브랜치 `day06` · 요구사항: 6일차 진료기록 사용자 요구사항 정의서
> 구현 담당은 [8. 담당 분배](#8-담당-분배)에 정리 · 인증·토큰 규칙은 `docs/5일차_USER_API_설계.md` 와 같음

## 1. 공통 규칙

| 항목 | 내용 |
|---|---|
| Base URL | `/api/v1` |
| 데이터 형식 | JSON. **진료기록 등록만** `multipart/form-data` (X-ray 파일 업로드) |
| 인증 | `Authorization: Bearer {access_token}` (모든 API) |
| 테스트 | Swagger `http://localhost:8005/docs` → Authorize 에 access token |

### 1.1 권한

| 구분 | 조건 | 해당 API |
|---|---|---|
| 의료인 | 승인된 유저(`staff`·`admin`) 중 부서가 `medical team`, 또는 `admin` | 환자 등록, 진료기록 등록 |
| 승인된 유저 | 권한이 `staff` 또는 `admin` (개발·의료·연구 전부) | 나머지 조회·수정·삭제 |
| 대기자 | 권한이 `pending` | 전부 **403** (요구사항: 마이페이지 외 접근 불가) |

### 1.2 X-ray 이미지 저장 (REQ-MDR-001 비고)

- 요구사항: "이미지 저장 경로는 서버가 실행되는 환경의 로컬 저장소에 저장"
- 저장 위치: 프로젝트 안 `media/xray-images/`, 파일 이름은 겹치지 않게 `UUID + 확장자`
- DB(`xray_images.image_url`)에는 **주소**만 저장: `/media/xray-images/3f2a...c1.png`
- 서버가 `/media` 를 열어 두어서, 이 주소를 브라우저에 그대로 넣으면 이미지가 보인다 (미리보기)
- 허용 확장자: `.jpg` `.jpeg` `.png`
- `media/` 폴더는 `.gitignore` 로 Git에서 제외 (환자 이미지는 저장소에 올리지 않는다)

### 1.3 입력값 검증

| 항목 | 규칙 | 실패 시 |
|---|---|---|
| 환자 name | 1~30자 (DB `String(30)`) | 422 |
| 환자 age | 0~150 | 422 |
| 환자 gender | `M` / `F` | 422 |
| 환자 phone_number | 숫자만 10~11자리, `01`로 시작 (DB `String(11)`) | 422 |
| 목록 min_age / max_age | 0~150, `min_age` ≤ `max_age` | 422 |
| chart_number | 1~50자 (DB `String(50)`, UNIQUE) | 422 / 중복 409 |
| symptoms | 1자 이상 | 422 |
| xray_image | 위 허용 확장자 | 400 |

### 1.4 공통 에러

| 코드 | 언제 |
|---|---|
| 400 | 허용되지 않는 이미지 형식 |
| 401 | 토큰 없음·만료·위조 |
| 403 | 대기자, 또는 의료인 전용 API를 의료인이 아닌 유저가 호출 |
| 404 | 환자·진료기록 없음 |
| 409 | 차트 번호 중복 |
| 422 | 입력값 형식 오류 |

---

## 2. API 목록

| ID | 기능 | Method | Endpoint | 권한 |
|---|---|---|---|---|
| REQ-PTNT-001 | 환자 등록 | POST | `/api/v1/patients` | 의료인 |
| REQ-PTNT-002 | 환자 목록 (검색·필터) | GET | `/api/v1/patients` | 승인된 유저 |
| REQ-PTNT-003 | 환자 상세 | GET | `/api/v1/patients/{patient_id}` | 승인된 유저 |
| REQ-PTNT-004 | 환자 정보 수정 | PATCH | `/api/v1/patients/{patient_id}` | 승인된 유저 |
| REQ-PTNT-005 | 환자 삭제 | DELETE | `/api/v1/patients/{patient_id}` | 승인된 유저 |
| REQ-MDR-001 | 진료기록 등록 (X-ray 업로드) | POST | `/api/v1/medical-records` | 의료인 |
| REQ-MDR-002 | 환자별 진료기록 목록 | GET | `/api/v1/patients/{patient_id}/medical-records` | 승인된 유저 |
| REQ-MDR-003 | 진료기록 상세 | GET | `/api/v1/medical-records/{record_id}` | 승인된 유저 |

주소는 `static/apis.js`(프론트)가 부르는 주소와 같게 맞췄다.

- 요구사항 정의서에 **진료기록 수정·삭제는 없어서** 만들지 않는다. 진료기록은 환자를 삭제할 때만 같이 지워진다.

### 프론트 호환 메모

레포의 프론트(`static/`)는 강사님 예시 기준이라 우리 API와 다른 값이 있다. 과제 확인은 Swagger로 하므로 API는 요구사항을 따른다.

| 항목 | 우리 API | 프론트가 기대하는 값 | 근거 |
|---|---|---|---|
| 성별 | `M` / `F` | `male` / `female` | 요구사항 정의서 "성별(M / F)" |
| 로그인 | JSON `{email, password}` | 폼(`username`, `password`) | 5일차 설계 (Swagger 토큰 붙여 넣기 방식) |
| 토큰 재발급 주소 | `/users/token/refresh` | `/users/refresh` | 5일차 설계 |
| 환자·진료기록 주소와 필드 이름 | 프론트와 같음 | 같음 | |

---

## 3. 환자 API

### 3.1 환자 등록 (REQ-PTNT-001)
`POST /api/v1/patients`

**Request Body**
```json
{ "name": "김환자", "age": 45, "gender": "M", "phone_number": "01012345678" }
```

**Response `201 Created`**
```json
{
  "id": 1,
  "name": "김환자",
  "age": 45,
  "gender": "M",
  "phone_number": "01012345678",
  "created_at": "2026-12-07T14:40:00",
  "updated_at": null
}
```
**Errors**: `401`, `403` 의료인 아님, `422`

### 3.2 환자 목록 (REQ-PTNT-002)
`GET /api/v1/patients`

**Query Parameters** (전부 선택, 같이 보내면 AND)

| 이름 | 타입 | 설명 | 예시 |
|---|---|---|---|
| name | string | 이름에 포함된 글자로 검색 | `김` |
| gender | `M` / `F` | 성별 필터 | `F` |
| min_age | int | 이 나이 이상 | `30` |
| max_age | int | 이 나이 이하 | `60` |

- 정렬: 최근 등록 순 (`id` 내림차순)

**Response `200 OK`**: 3.1 응답 형식의 배열 (고유 ID, 이름, 나이, 성별, 연락처, 생성일시, 수정일시)

**Errors**: `401`, `403`, `422` 나이 범위 오류(`min_age` > `max_age`)

### 3.3 환자 상세 (REQ-PTNT-003)
`GET /api/v1/patients/{patient_id}`

**Path Parameters**
- `patient_id` | int | 환자 고유 ID | `1`

**Response `200 OK`**
```json
{
  "id": 1,
  "name": "김환자",
  "age": 45,
  "gender": "M",
  "phone_number": "01012345678"
}
```
- 요구사항 REQ-PTNT-003 확인 항목(이름·성별·연락처·나이)만 보낸다. 생성·수정 일시는 목록(3.2)에서 본다.

**Errors**: `401`, `403`, `404`

### 3.4 환자 정보 수정 (REQ-PTNT-004)
`PATCH /api/v1/patients/{patient_id}`

**Request Body** (보낸 항목만 수정, Partial)
```json
{ "name": "김환자", "phone_number": "01098765432" }
```
**Response `200 OK`**: 수정된 환자 (3.1 형식, `updated_at` 이 채워짐)

**Errors**: `401`, `403`, `404`, `422`

### 3.5 환자 삭제 (REQ-PTNT-005)
`DELETE /api/v1/patients/{patient_id}`

**Response `204 No Content`**

- DB: `patients` 를 지우면 `ON DELETE CASCADE` 로 진료기록 → X-ray 행 → AI 분석 결과까지 같이 지워진다.
- 디스크: 요구사항이 "X-Ray 이미지도 함께 **영구** 삭제"라서, DB 삭제가 끝난 뒤 `media/xray-images/` 의 실제 파일도 지운다.
  DB가 먼저인 이유: DB 삭제가 실패하면 파일은 남아 있어야 기록과 맞기 때문이다.
- 확인 팝업("관련 데이터가 모두 삭제됩니다")은 프론트 담당. 서버는 요청이 오면 바로 지운다.

**Errors**: `401`, `403`, `404`

---

## 4. 진료기록 API

### 4.1 진료기록 등록 (REQ-MDR-001)
`POST /api/v1/medical-records` · `Content-Type: multipart/form-data`

**Form Data**

| 필드 | 타입 | 필수 | 예시 |
|---|---|---|---|
| patient_id | int | Y | `1` |
| chart_number | string | Y | `20261207-0001` |
| symptoms | string | Y | `발열, 기침, 황록색 객담` |
| xray_image | file | Y | `chest.png` |

**Response `201 Created`**
```json
{
  "id": 1,
  "patient_id": 1,
  "chart_number": "20261207-0001",
  "symptoms": "발열, 기침, 황록색 객담",
  "xray_image_url": "/media/xray-images/3f2a9c1e5b7d4e8a.png",
  "created_at": "2026-12-07T14:45:00"
}
```

처리 순서
1. 환자가 있는지 확인 → 없으면 404
2. 차트 번호 중복 확인 → 있으면 409
3. 확장자 확인 → 허용 안 되면 400
4. 파일을 `media/xray-images/` 에 저장
5. `medical_records` 1행 + `xray_images` 1행(`uploader_id` = 올린 사람, `shooting_datetime` = 비움) 저장
6. 5번이 실패하면 4번에서 저장한 파일을 지운다 (DB에 없는 파일이 남지 않게)

**Errors**: `400` 이미지 형식, `401`, `403` 의료인 아님, `404` 환자 없음, `409` 차트 번호 중복, `422`

### 4.2 환자별 진료기록 목록 (REQ-MDR-002)
`GET /api/v1/patients/{patient_id}/medical-records`

**Response `200 OK`** (최근 순)
```json
[
  {
    "id": 1,
    "chart_number": "20261207-0001",
    "symptoms": "100자를 넘으면 앞 100자 + ...",
    "created_at": "2026-12-07T14:45:00"
  }
]
```
- 증상이 100자를 넘으면 **앞 100자 + `...`** 로 줄여서 보낸다 (요구사항). 전체 증상은 상세 조회에서 본다.

**Errors**: `401`, `403`, `404` 환자 없음

### 4.3 진료기록 상세 (REQ-MDR-003)
`GET /api/v1/medical-records/{record_id}`

**Response `200 OK`**: 4.1 응답과 같은 형식 (증상 전체 + `xray_image_url`)

**Errors**: `401`, `403`, `404`

---

## 5. 비기능 요구사항

| ID | 내용 | 대응 |
|---|---|---|
| NFR-PTNT-001, NFR-MDR-001 | 3초 이내 응답 | 비동기 DB 세션, 진료기록 상세는 X-ray를 한 번에 함께 읽음(`selectinload`), 이미지 파일은 DB가 아니라 디스크에 저장 |

**확인 방법**: Swagger에서 Execute 하면 응답 아래에 `Request duration: 12 ms` 처럼 걸린 시간이 나온다 (`main.py` 의 `displayRequestDuration`). 통합 테스트 때 8개 API 모두 **3000 ms 미만**인지 본다. X-ray 업로드는 파일 크기에 따라 가장 오래 걸리니 실제 흉부 X-ray 크기(수 MB) 이미지로 한 번 확인한다.

## 6. 코드 구조

| 파일 | 하는 일 |
|---|---|
| `app/apis/deps.py` | `get_current_active_user`(대기자 403), `get_current_medical`(의료인 아니면 403) 추가 |
| `app/schemas/patients.py`, `medical_records.py` | 요청·응답 모양과 검증 |
| `app/repositories/patient_repository.py`, `medical_record_repository.py` | DB 쿼리 |
| `app/services/patient_service.py`, `medical_record_service.py` | 404·409 판단, 파일 저장·삭제 |
| `app/apis/patients.py`, `medical_records.py` | 라우터 |
| `app/core/files.py` | X-ray 파일 저장·삭제 도우미 |

## 7. 테스트용 계정

```bash
uv run python -m app.dev.create_test_user doctor@test.com staff medical   # 의료인 (등록 가능)
uv run python -m app.dev.create_test_user dev@test.com staff dev          # 개발진 (등록 403 확인용)
uv run python -m app.dev.create_test_user wait@test.com pending dev       # 대기자 (전부 403 확인용)
```

## 8. 담당 분배

| 담당 | 기능 | 주 작업 파일 |
|---|---|---|
| 정재영 (JJY) | 공통 뼈대, 환자 등록, 환자 삭제(파일 정리 포함), 최종 통합 | `deps.py`, `patient_service.py`, `core/files.py` |
| 배성현 (BSH) | 진료기록 등록 (X-ray 업로드) | `medical_record_service.py`, `apis/medical_records.py` |
| 조연주 (JYJ) | 환자 목록 (이름 검색, 성별·나이 필터) | `patient_repository.py`, `apis/patients.py` |
| 이예지 (LYJ) | 환자 상세 + 진료기록 상세 | `apis/patients.py`, `apis/medical_records.py` |
| 서준식 (SJS) | 환자 정보 수정 + 진료기록 목록 | `patient_service.py`, `medical_record_service.py`, `apis/*.py` |
