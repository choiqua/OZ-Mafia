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
| 파일 | `worker/models/pneumonia_model.pth` (가중치만 저장한 `state_dict`, 44.8MB) |
| 구조 | `torchvision.models.resnet18(num_classes=2)` → 두 칸(0 정상, 1 폐렴) |
| 학습 | ImageNet 사전학습 ResNet18을 흉부 X-ray로 fine-tuning (인공지능 트랙 해커톤, 정재영 실험 `resnet18_224_aug_cw`) |
| 전처리 | 흑백을 3채널로 복사 → 224×224로 크기 조정 (비율 무시, 패딩 없음) → 0~1 숫자 → ImageNet 평균·표준편차로 정규화 |
| 판정 | 폐렴 확률(softmax 1번 칸) ≥ 0.5 이면 폐렴 |
| 올리는 시점 | 서버가 켜질 때 한 번 (`app/main.py` lifespan) + 빈 사진으로 워밍업. 요청마다 다시 읽지 않는다 |
| 모델 이름 | `ResNet18-Pneumonia-v2` (결과의 `ai_model`에 저장, 같은 결과 재사용 기준) |
| 코드 | `worker/model.py` 의 `pneumonia_model.predict(이미지 경로)` |

모델 변경 이력

| 버전 | 모델 | 바꾼 이유 |
|---|---|---|
| v1 | `SimpleCNN-Pneumonia-v1` (과제 샘플, 128 흑백) | 처음 연결용 |
| v2 | `ResNet18-Pneumonia-v2` (해커톤 모델) | v1이 평가 기준(4장) 미달. 과제 안내대로 인공지능 트랙에서 만든 모델로 교체 |

이름이 바뀌었으므로 v1으로 예측했던 진료기록도 다시 요청하면 v2로 새로 예측된다 (v1 결과는 목록에 그대로 남음).

통째 저장본(`model.pth`)을 쓰지 않는 이유

- 모델 구조까지 파일 안의 파이썬 코드로 저장돼 있어서, 안전 모드(`torch.load(weights_only=True)`)로는 열리지 않는다. 안전 모드를 끄고 열면 파일 안의 코드가 실행될 수 있다.
- 환자 데이터를 다루는 서버라서 숫자(가중치)만 읽는 쪽을 택했다.

### 1.2 결과 값 규칙

| 필드 | 규칙 |
|---|---|
| `is_pneumonia` | 모델이 고른 칸이 1이면 `true` |
| `confidence` | 모델이 고른 쪽의 확률(0~1)에 100을 곱하고 소수 둘째 자리에서 반올림 (예: `0.77094` → `77.09`). DB 칸이 `Numeric(5,2)`, 0~100 검사가 있어서 % 단위로 저장 |
| `heatmap_url` | 요구사항상 선택이라 이번엔 만들지 않는다. DB 칸이 비우기 금지(NOT NULL)라 `""`로 저장하고, 응답에서는 `null` |
| `ai_model` | `ResNet18-Pneumonia-v2` |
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
  "ai_model": "ResNet18-Pneumonia-v2",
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
    "ai_model": "ResNet18-Pneumonia-v2",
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

### 4.1 검증 결과

검증 데이터: Kermany 흉부 X-ray 공식 test셋 624장 (정상 234 / 폐렴 390, Hugging Face `hf-vision/chest-xray-pneumonia`)
방법: 웹 서버와 같은 코드(`worker/model.py`의 `predict`), CPU, threshold 0.5

| 모델 | AUC | Accuracy (≥ 80%) | Recall (≥ 90%) | Specificity | FN | 판정 |
|---|---|---|---|---|---|---|
| v1 SimpleCNN (과제 샘플) | 0.8818 | 79.5% | 80.0% | 78.6% | 78 | ❌ 둘 다 미달 |
| **v2 ResNet18 (현재)** | **0.9838** | **94.2%** | **98.7%** | **86.8%** | **5** | ✅ 통과 |

- v1은 폐렴 환자 390명 중 78명을 정상으로 놓쳤고, v2는 5명이다.
- v2의 남은 약점은 정상 234명 중 31명을 폐렴으로 보는 것(FP)이다. 선별 단계에서는 놓치는 것(FN)보다 덜 위험하지만, 추가 검사 부담이 생긴다.

### 4.2 검증 방법에 대한 주의

- Kermany test셋은 인공지능 트랙 해커톤(데이콘)의 평가 데이터와 같다.
- 그래서 웹 배포용으로 확정한 모델 1개(v2)에 대해서만 threshold 0.5 고정으로 1회 평가했고, 그 결과는 해커톤 모델 선택과 제출에 쓰지 않았다.
- v2는 Kermany test 결과를 보기 전에 해커톤 쪽에서 Val(데이콘 train에서 뗀 1,044장)과 데이콘 Public 점수로 확정했다 (확정 2026-12-08 23시).
- v1 평가 때는 test에서 threshold를 바꿔 보기도 했지만(0.35에서 Recall 90%), test로 threshold를 고르면 점수가 부풀려지므로 판정에는 0.5 결과만 쓴다.

### 4.3 한계

- 학습·검증 데이터가 한 병원(광저우)의 1~5세 소아 X-ray다. 성인이나 다른 병원 장비 사진에서는 성능이 달라질 수 있다.
- 모델이 틀릴 때도 높은 확률로 확신하며 틀리는 경우가 있어서, 확률만으로 위험도를 나누는 데는 한계가 있다. 최종 판단은 의료진이 한다.
- 모델을 바꾸면 같은 구조의 가중치만 바꾸고 `MODEL_NAME` 버전을 올린 뒤, 4.1 표에 한 줄을 추가한다.

---

## 5. 응답 시간 (NFR-PRED-002)

요구사항: 모든 API 3초 이내. Swagger의 `Request duration`으로 확인한다.

| 측정 (v2 ResNet18) | 첫 예측 | 같은 기록 재요청 (저장 결과) | 결과 목록 |
|---|---|---|---|
| 1회 | 139 ms | 7 ms | 9 ms |
| 2회 | 82 ms | 8 ms | 7 ms |
| 3회 | 92 ms | 7 ms | 5 ms |
| 판정 | ✅ 3000 ms 미만 | ✅ | ✅ |

- 측정: 서버를 켠 상태에서 실제 흉부 X-ray(Kermany test 사진)로 진료기록을 새로 만들어 3회 반복, CPU
- 모델 예측만 따로 재면 1장에 중앙 40ms (test 624장 기준, 전처리 포함)
- v1(SimpleCNN) 때는 첫 예측 26~62 ms였다. 모델이 커졌지만 여전히 기준의 5% 이하다
- 재요청은 모델을 다시 돌리지 않아서 첫 예측보다 빠르다 (REQ-PRED-001의 저장 결과 재사용 확인)
- 모델을 서버 시작 때 한 번 올려 두므로 요청마다 파일을 읽는 시간이 없다.
- 예측 계산은 별도 스레드(`run_in_threadpool`)에서 돌려서, 계산하는 동안에도 서버가 다른 요청을 받는다.
