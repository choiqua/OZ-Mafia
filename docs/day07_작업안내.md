# day07 작업 안내 · AI 폐렴 예측 API 🫁

> 설계서: `docs/6일차_폐렴예측_API_설계.md` (과제가 정한 파일 이름이라 7일차여도 **6일차**로 씀)
> 각자 맡은 **`[이니셜]` 블록 안의 `TODO`만** 채우면 끝! 블록 밖은 건드리지 않기
> 오늘도 **Docker 필요** (진료기록과 예측 결과를 DB에 넣고 꺼내야 해서)

## 0. 오늘 내 할 일 (먼저 확인!)

오늘 참여: JJY, BSH, SJS, LYJ (JYJ는 이번 과제부터 분배 제외)

| 담당 | 브랜치 | 고칠 곳 (`TODO [이니셜]` 검색) | 할 일 | 상태 |
|---|---|---|---|---|
| 배성현 BSH | `day07-BSH` | `repositories/ai_analysis_repository.py`, `services/ai_analysis_service.py`, `apis/medical_records.py` | **예측 실행** `POST /medical-records/{record_id}/predict` + 설계서 3.1 명세 | ✅ PR #36 |
| 서준식 SJS | `day07-SJS` | `repositories/ai_analysis_repository.py`, `services/ai_analysis_service.py`, `apis/medical_records.py` | **예측 결과 목록** `GET /medical-records/{record_id}/analyses` + 설계서 3.2 명세 | ✅ PR #37 |
| 정재영 JJY | `day07` (뼈대 직접) | `worker/model.py`, `pyproject.toml`, 공통 뼈대 | 모델 파일 복사, 모델을 메모리에 올리고 예측하는 코드, torch 설치, 설계서 공통 부분 | ✅ |
| 이예지 LYJ | `day07-LYJ` | `schemas/ai_analysis_results.py`, `docs/6일차_폐렴예측_API_설계.md` 5장 | 응답 스키마 `heatmap_url` 정리 (`""` → `null`) + 통합 후 응답 시간 측정 | ✅ PR #38 (응답 시간 측정은 조장이 대신) |
| 조연주 JYJ | 분배 제외 → JJY | `docs/6일차_폐렴예측_API_설계.md` | 모델 평가 기준(NFR-PRED-001) 정리 | 조장 대신 ✅ |

> 다 끝나면 상태 칸만 ✅로 바꾸고 할 일 내용은 그대로 둬요 (나중에 "내 분량이 뭐였지?" 할 때 여기 보기)
> VS Code `Cmd + Shift + F` (윈도우 `Ctrl + Shift + F`) → `TODO [내이니셜]` 검색

---

## 오늘 과제 한눈에 보기

| 단계 | 할 일 | 완료 조건 |
|---|---|---|
| 1 | 모델 파일을 `worker/models`에 넣고 `worker/model.py`에 예측 코드 | `day07` → `main` 병합 |
| 2 | 폐렴 예측 API 설계 | `docs/6일차_폐렴예측_API_설계.md` 작성 → `main` 병합 |
| 3 | API 2개 구현 | Swagger에서 X-ray로 예측 결과가 나오면 성공 |

⚠️ 과제 조건: **AI 도구를 써도 되지만, 팀원 모두가 코드와 명세를 이해해야 해요.** 맨 아래 "이해 체크 5문제"를 PR 올리기 전에 꼭 풀어 보기!

### 만들 API (2개)

| 요구사항 | 기능 | 메서드 | 경로 (프론트 `static/apis.js`가 이미 이 주소로 부름) | 담당 |
|---|---|---|---|---|
| REQ-PRED-001 | 폐렴 예측 실행 | POST | `/api/v1/medical-records/{record_id}/predict` | BSH |
| REQ-PRED-002 | 예측 결과 목록 | GET | `/api/v1/medical-records/{record_id}/analyses` | SJS |

권한: 의료인, 개발진, 연구진 **모두 가능** → 승인된 사용자면 OK (`get_current_active_user`, 이미 있음)

### 미리 정해둔 것 (조장 결정)

| 항목 | 결정 | 이유 |
|---|---|---|
| 모델 파일 | `model_state_dict.pth`(가중치만)를 `worker/models/pneumonia_model.pth`로 씀 | 통째 파일(`model.pth`)은 GPU(`cuda:0`)에서 저장돼 있고, 여는 순간 파일 안 코드가 실행될 수 있어서 보안상 위험해요 |
| 모델 올리는 시점 | 서버 켜질 때 **한 번만** | 요청마다 모델을 다시 읽으면 느려요 (3초 규칙) |
| confidence | 모델은 0~1로 줌 → **×100 해서 소수 둘째 자리**로 저장 (예: `0.7709` → `77.09`) | DB 칸이 0~100 사이 숫자라서 |
| 같은 진료기록 + 같은 모델 | 예측을 **다시 안 하고** 저장된 결과를 그대로 돌려줌 | 요구사항 REQ-PRED-001 |
| 히트맵 | 이번엔 안 만듦 (요구사항에서 선택) → DB엔 `""`, 응답엔 `null` | DB 칸이 비우기 금지라서 빈 글자로 저장 |
| 모델 이름 | `SimpleCNN-Pneumonia-v1` | 나중에 모델을 바꾸면 이 이름만 바꾸면 새 예측이 쌓여요 |

---

## 1. 준비 (한 줄씩)

Docker Desktop 먼저 켜기 🐳

```bash
git switch main
git pull
git switch -c day07-이니셜 origin/day07    # 예: git switch -c day07-SJS origin/day07
git branch                                # * day07-이니셜 확인
uv sync                                   # 오늘은 torch가 새로 깔려서 몇 분 걸려요 ☕
docker compose up -d mysql
uv run alembic upgrade head               # 새 테이블 없음, (head) 확인만
```

> `uv sync`가 오래 걸리는 건 정상이에요. 중간에 끄지 말기!
> 끝나고 `uv run python -c "import torch; print(torch.__version__)"` 했을 때 숫자가 나오면 설치 성공
> 맥은 Apple 칩(M1 이상) + macOS 14 이상이어야 torch가 깔려요. 윈도우는 64비트면 OK

## 2. 테스트 준비

```bash
uv run python -m app.dev.create_test_user doctor@test.com staff medical    # 의료인 (진료기록 등록용)
uv run python -m app.dev.create_test_user res@test.com staff research      # 연구진 (예측도 되는지 확인용)
```

서버 켜기 (터미널은 두 개! 하나는 서버 전용)

```bash
uv run fastapi dev app/main.py --port 8005
```

http://localhost:8005/docs → 🔓 Authorize → 의료인 토큰 (앞에 `Bearer` 붙이지 않기)

1. `POST /patients`로 환자 한 명 등록
2. `POST /medical-records`로 진료기록 등록, `xray_image`에 흉부 X-ray 사진 넣기
   - X-ray가 없으면 아무 `.png`/`.jpg`나 괜찮아요. 결과가 이상하게 나올 뿐, API는 똑같이 돌아가요
3. 응답의 진료기록 `id`를 기억해 두기 → 이게 오늘 쓰는 `record_id`

## 3. 올리기

```bash
git branch                                # * day07-이니셜
git status                                # 내 담당 파일만 바뀌었는지
git add app docs
git commit -m "feat: [이니셜] 기능 이름"
git push -u origin day07-이니셜
```
GitHub → Compare & pull request → base **`day07`** 확인 → PR 양식의 **이해 체크** 칸에 답 + 체크리스트 + Swagger 캡처 붙이고 Create

---

## 담당별 상세

### 🔵 BSH 배성현 · 예측 실행 (POST predict)
오늘의 핵심이에요. 진료기록에 붙은 X-ray를 모델에 넣고 결과를 저장해요. 진료기록 찾기(`get_record_or_404`), 주소 → 파일 경로(`xray_path_from_url`), 모델 돌리고 % 바꾸기(`run_prediction`)는 조장이 만들어 둬서 **불러 쓰기만** 하면 돼요.

- `repositories/ai_analysis_repository.py` → `get_by_record_and_model` (record_id랑 모델 이름이 둘 다 같은 결과 한 개)
- `services/ai_analysis_service.py` → `predict` (주석 순서 1~5 그대로)
  1. 진료기록 없으면 **404**
  2. 같은 모델 결과가 이미 있으면 **그대로 return** (모델 안 돌림)
  3. X-ray가 없으면 **400**
  4. 이미지 파일이 디스크에 없으면 **404**
  5. 예측 → confidence ×100 → 저장 → return
- `apis/medical_records.py` → `predict_pneumonia`
- 설계서 → `3.1 폐렴 예측 실행`의 `TODO [BSH]` 주석 자리 채우기

확인할 것:
- 진료기록 id로 Execute → **200**, `is_pneumonia`, `confidence`(0~100), `ai_model` 나옴
- **한 번 더 Execute** → `id`랑 `created_at`이 처음과 **똑같아야** 성공 (새로 예측 안 함)
- 없는 id(999) → **404**
- 연구진 토큰으로도 → **200**
- 응답 시간(Request duration) **3000 ms 미만**

🔍 생각해 볼 것: 2번(이미 있는지 확인)을 3·4번보다 먼저 하는 이유는? X-ray 파일이 지워진 뒤에도 예전 결과는 보여줄 수 있을까요?

### 🟡 SJS 서준식 · 예측 결과 목록 (GET analyses)
6일차 "진료기록 목록"과 **거의 같은 모양**이에요 👍

- `repositories/ai_analysis_repository.py` → `list_by_record` (최신순)
- `services/ai_analysis_service.py` → `list_by_record` (진료기록 없으면 404 → 목록 return)
- `apis/medical_records.py` → `get_record_analyses`
- 설계서 → `3.2 예측 결과 목록`의 `TODO [SJS]` 주석 자리 채우기

확인할 것:
- 예측하기 전 → `[]` (빈 목록)
- 성현님 예측이 합쳐진 뒤 → 결과 1개 (`heatmap_url`이 `null`인 건 예지님 몫이 합쳐진 뒤)
- ⚠️ `schemas/ai_analysis_results.py`는 예지님 담당이라 건드리지 않기
- 없는 진료기록(999) → **404**

### 🟢 LYJ 이예지 · 응답 스키마 정리 + 응답 시간 측정
결과가 화면에 바로 보이는 일이에요 ✨

1. `schemas/ai_analysis_results.py` → `empty_heatmap_to_none`
   - `""`(빈 글자)이 오면 `None`, 아니면 그대로 return
   - 6일차 준식님이 만든 `schemas/medical_records.py`의 `shorten_symptoms`와 **같은 모양**이라 그거 보고 따라 하면 돼요
   - 이번엔 함수 하나라 **스키마 파일만** 고치면 끝!
2. 설계서 5장 응답 시간 표 (성현님·준식님 PR이 `day07`에 합쳐진 뒤, 조장이 알려주면)
   - `day07`을 pull 받고 Swagger에서 ① 첫 예측 ② 같은 기록 다시 예측 ③ 결과 목록을 눌러 `Request duration` 숫자를 표에 적기
   - 캡처 3장을 PR에 붙이기

확인할 것:
- 성현님 예측이 합쳐진 뒤 예측 결과의 `heatmap_url`이 `""`가 아니라 **`null`**로 나오면 성공
- 응답 시간이 전부 **3000 ms 미만**인지

### 🟠 JJY 정재영 · 모델 + 공통 뼈대 (+ JYJ 몫)
- `worker/models/pneumonia_model.pth` (가중치 파일), `worker/model.py` (`SimpleCNN` 구조, 서버 켤 때 한 번 올리기, 이미지 → 결과)
- `pyproject.toml`에 torch, torchvision, pillow 추가 (CPU 전용 버전), `main.py`에서 서버 시작 시 모델 올리기
- 설계서 공통 부분 (결정사항, 에러 표) + 모델 평가 기준(NFR-PRED-001, 연주님 몫)

---

## 이해 체크 5문제 (PR에 답 적기 ✍️)

AI로 짜도 되지만 **설명은 내 말로!** 한두 줄이면 충분해요.

1. 모델을 요청마다 읽지 않고 서버 켤 때 한 번만 올리는 이유는?
2. `model.pth`(통째)와 `model_state_dict.pth`(가중치만)의 차이는? 우리는 왜 가중치만 쓸까?
3. 같은 진료기록에 예측 버튼을 두 번 누르면 무슨 일이 일어나야 할까? 왜?
4. 모델이 `0.7709`를 줬는데 DB에는 `77.09`로 저장해요. 왜 바꿀까?
5. 요구사항에서 "폐렴 환자를 정상으로 오진(FN)"이 가장 위험하다고 해요. 그래서 어떤 지표(Recall / Accuracy)를 더 중요하게 볼까?

---

더 찾아볼 키워드: PyTorch `state_dict`, `torch.load(weights_only=True)`, `model.eval()`과 `torch.no_grad()`, softmax, FastAPI lifespan, Recall vs Accuracy
