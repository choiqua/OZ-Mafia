# 6일차 AI 폐렴 예측 API 설계

> OZ-Mafia 조 · 작업 브랜치 `day07` · 요구사항: 6일차 AI 폐렴 예측 사용자 요구사항 정의서 (1)
> 파일 이름은 과제가 정한 대로 `6일차_...` (작업은 7일차)
> 인증·토큰 규칙은 `docs/5일차_USER_API_설계.md`, 진료기록·X-ray 저장 규칙은 `docs/6일차_환자관리_API_설계.md` 와 같음

## 1. 공통 규칙

| 항목 | 내용 |
|---|---|
| Base URL | `/api/v1` |
| 데이터 형식 | JSON (요청 body 없음, 경로의 `record_id`만 사용) |
| 인증 | `Authorization: Bearer {access_token}` (모든 API) |
| 권한 | 승인된 유저(`staff`·`admin`)면 부서와 상관없이 가능 (의료인·개발진·연구진). 대기자(`pending`)는 403 |
| 테스트 | Swagger `http://localhost:8005/docs` → Authorize 에 access token |

### 1.1 예측 모델

| 항목 | 내용 |
|---|---|
| 파일 | `worker/models/pneumonia_model.pth` (가중치만 저장한 `state_dict`) |
| 구조 | `SimpleCNN`: 흑백 1채널 128×128 → Conv 2층 → Linear → 두 칸(0 정상, 1 폐렴) |
| 전처리 | 흑백 변환 → 128×128로 크기 조정 → 0~1 숫자로 변환 |
| 올리는 시점 | 서버가 켜질 때 한 번 (`app/main.py` lifespan). 요청마다 다시 읽지 않는다 |
| 모델 이름 | `SimpleCNN-Pneumonia-v1` (결과의 `ai_model`에 저장, 같은 결과 재사용 기준) |
| 코드 | `worker/model.py` 의 `pneumonia_model.predict(이미지 경로)` |

통째 저장본(`model.pth`)을 쓰지 않는 이유

- GPU(`cuda:0`)에서 저장된 파일이라 CPU 서버에서 바로 열리지 않는다.
- 모델 구조까지 파일 안의 파이썬 코드로 저장돼 있어서, 안전 모드(`torch.load(weights_only=True)`)로는 열리지 않는다. 안전 모드를 끄고 열면 파일 안의 코드가 실행될 수 있다.
- 환자 데이터를 다루는 서버라서 숫자(가중치)만 읽는 쪽을 택했다.

### 1.2 결과 값 규칙

| 필드 | 규칙 |
|---|---|
| `is_pneumonia` | 모델이 고른 칸이 1이면 `true` |
| `confidence` | 모델이 고른 쪽의 확률(0~1)에 100을 곱하고 소수 둘째 자리에서 반올림 (예: `0.77094` → `77.09`). DB 칸이 `Numeric(5,2)`, 0~100 검사가 있어서 % 단위로 저장 |
| `heatmap_url` | 요구사항상 선택이라 이번엔 만들지 않는다. DB 칸이 비우기 금지(NOT NULL)라 `""`로 저장하고, 응답에서는 `null` |
| `ai_model` | `SimpleCNN-Pneumonia-v1` |
| `created_at` | 예측 수행 일시 (DB가 채움) |

### 1.3 공통 에러

| 코드 | 언제 |
|---|---|
| 400 | 진료기록에 X-ray가 등록돼 있지 않음 |
| 401 | 토큰 없음·만료·위조 |
| 403 | 대기자 |
| 404 | 진료기록 없음, 또는 X-ray 파일이 서버에서 사라짐 |

---

## 2. API 목록

| ID | 기능 | Method | Endpoint | 권한 | 담당 |
|---|---|---|---|---|---|
| REQ-PRED-001 | 폐렴 예측 실행 | POST | `/api/v1/medical-records/{record_id}/predict` | 승인된 유저 | BSH |
| REQ-PRED-002 | 예측 결과 목록 | GET | `/api/v1/medical-records/{record_id}/analyses` | 승인된 유저 | SJS |

주소는 프론트(`static/apis.js`)의 `predictPneumonia`, `getMedicalRecordAnalyses`가 부르는 주소와 같다.
프론트는 진료기록 상세 화면의 "AI 예측 결과보기" 버튼으로 예측을 실행하고, 결과 목록을 다시 불러와 표로 보여 준다.

---

## 3. API 상세

### 3.1 폐렴 예측 실행 (REQ-PRED-001) · BSH
`POST /api/v1/medical-records/{record_id}/predict`

**Path Parameters**

| 이름 | 타입 | 설명 | 예시 |
|---|---|---|---|
| record_id | int | 예측할 진료기록 번호 | `2` |

**Response `200 OK`**
```json
{
  "id": 1,
  "record_id": 2,
  "is_pneumonia": true,
  "confidence": 93.5,
  "heatmap_url": null,
  "ai_model": "SimpleCNN-Pneumonia-v1",
  "created_at": "2026-12-08T07:50:00"
}
```

처리 순서
1. 진료기록이 있는지 확인 → 없으면 404
2. 같은 진료기록 + 같은 모델의 결과가 이미 있으면 모델을 돌리지 않고 저장된 결과를 그대로 돌려준다 (그래서 항상 200)
3. X-ray 이미지가 없으면 400
4. 첫 번째 X-ray의 주소를 파일 경로로 바꾸고, 디스크에 파일이 없으면 404
5. 모델로 예측 → confidence를 ×100(%)으로 바꿔 `ai_analysis_results`에 저장 → 결과 반환

**Errors**: `400` X-ray 이미지가 없는 진료기록, `401`, `403` 대기자, `404` 진료기록 없음 또는 X-ray 파일 없음

### 3.2 예측 결과 목록 (REQ-PRED-002) · SJS
`GET /api/v1/medical-records/{record_id}/analyses`

#### Path Parameters
| 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|
| `record_id` | `int` | O | 조회할 진료기록 ID |

#### 정렬 순서
- 최신순 (`id` 내림차순, `ORDER BY id DESC`)

#### Response 200 예시 JSON
결과가 있을 때:
```json
[
  {
    "id": 1,
    "record_id": 1,
    "is_pneumonia": true,
    "confidence": 77.09,
    "heatmap_url": null,
    "ai_model": "SimpleCNN-Pneumonia-v1",
    "created_at": "2026-12-08T16:00:00"
  }
]
```

결과가 없을 때:
```json
[]
```

#### Errors
| 상태 코드 | 설명 |
|---|---|
| 401 | 로그인이 필요하거나 유효하지 않은 토큰인 경우 |
| 403 | 승인 대기 중인 사용자인 경우 |
| 404 | 해당 record_id 의 진료기록이 존재하지 않는 경우 |

---

## 4. 모델 평가 기준 (NFR-PRED-001)

요구사항이 정한 판정 기준. 서버 API가 아니라 **어떤 모델을 쓸지 고를 때** 보는 기준이다.

| 결과 | 뜻 |
|---|---|
| TP | 폐렴 환자를 폐렴으로 진단 |
| FP | 정상인데 폐렴으로 오진 |
| FN | 폐렴 환자를 정상으로 오진 ⚠️ 가장 위험 |
| TN | 정상을 정상으로 진단 |

| 지표 | 기준 | 계산 | 의미 |
|---|---|---|---|
| Recall (민감도) | 0.90~0.95 (최소 0.90) | TP / (TP + FN) | 실제 폐렴 환자를 얼마나 놓치지 않는가 |
| Accuracy (보조) | 0.80~0.90 | (TP + TN) / 전체 | 전체 중 맞힌 비율 |

FN이 가장 위험한 이유: 폐렴 환자를 정상으로 보내면 치료가 늦어진다. FP는 추가 검사로 바로잡을 수 있다. 그래서 Accuracy보다 Recall을 먼저 본다.

- 이번 모델은 과제에서 받은 샘플(`model_state_dict.pth`)이다. 인공지능 트랙 과제에서 Recall 기준을 넘는 모델을 만들면 같은 구조의 가중치 파일만 바꾸고 `MODEL_NAME`을 올린다 (예: `-v2`). 이름이 바뀌면 같은 진료기록도 새 모델로 다시 예측된다.

---

## 5. 응답 시간 (NFR-PRED-002)

요구사항: 모든 API 3초 이내. Swagger의 `Request duration`으로 확인한다.

| 측정 | 첫 예측 | 같은 기록 재요청 (저장 결과) | 결과 목록 |
|---|---|---|---|
| 1회 | 62 ms | 8 ms | 8 ms |
| 2회 | 26 ms | 8 ms | 7 ms |
| 3회 | 26 ms | 6 ms | 6 ms |
| 판정 | ✅ 3000 ms 미만 | ✅ | ✅ |

- 측정: `day07` 통합본 (PR #36·#37·#38 머지 후), 서버를 켠 상태에서 1500×1200 X-ray 이미지로 진료기록을 새로 만들어 3회 반복, CPU
- 재요청은 모델을 다시 돌리지 않아서 첫 예측보다 빠르다 (REQ-PRED-001의 저장 결과 재사용이 동작한다는 확인이기도 함)
- 첫 1회가 조금 느린 것은 DB 연결 등 서버의 첫 요청 준비 시간이다

- 모델을 서버 시작 때 한 번 올려 두므로 요청마다 파일을 읽는 시간이 없다.
- 예측 계산은 별도 스레드(`run_in_threadpool`)에서 돌려서, 계산하는 동안에도 서버가 다른 요청을 받는다.
