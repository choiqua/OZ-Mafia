# day06 작업 안내 · 환자관리 + 진료기록 API 🏥

> 설계서: `docs/6일차_환자관리_API_설계.md` · 각자 맡은 **`[이니셜]` 블록 안의 `TODO`만** 채우면 끝!
> 블록 밖은 절대 건드리지 않기 (여러 명이 같은 파일을 고치기 때문에 블록 밖을 고치면 충돌 나요)
> 오늘은 **Docker 필요** (DB에 환자·진료기록을 넣고 꺼내는 테스트를 해야 해서)

## 담당

| 담당 | 기능 | 고칠 곳 (`TODO [이니셜]` 검색) |
|---|---|---|
| 배성현 BSH | 진료기록 등록 (X-ray 업로드) | `services/medical_record_service.py`, `apis/medical_records.py` |
| 조연주 JYJ | 환자 목록 (이름 검색, 성별·나이 필터) | `repositories/patient_repository.py`, `services/patient_service.py`, `apis/patients.py` |
| 이예지 LYJ | 환자 상세 + 진료기록 상세 | `services/patient_service.py`, `services/medical_record_service.py`, `apis/patients.py`, `apis/medical_records.py` |
| 서준식 SJS | 환자 정보 수정 + 진료기록 목록 | `schemas/medical_records.py`, `services/*.py`, `apis/*.py` |
| 정재영 JJY | 공통 뼈대, 환자 등록, 환자 삭제 | 완료 ✅ |

> VS Code에서 `Cmd + Shift + F` (윈도우 `Ctrl + Shift + F`) → `TODO [내이니셜]` 검색하면 내 자리가 전부 나와요

---

## 1. 준비 (한 줄씩)

Docker Desktop 먼저 켜기 🐳

```bash
git switch main
git branch                                # * main 확인
git pull
git switch -c day06-이니셜 origin/day06    # 예: git switch -c day06-LYJ origin/day06
git branch                                # * day06-이니셜 확인
uv sync
docker compose up -d mysql
uv run alembic upgrade head               # 이번엔 새 테이블 없음, (head) 확인만
```

## 2. 테스트용 계정 만들기

오늘은 **부서**가 중요해요. 환자·진료기록 **등록은 의료인만** 할 수 있어요.

```bash
uv run python -m app.dev.create_test_user doctor@test.com staff medical   # 의료인 토큰 (등록 가능)
uv run python -m app.dev.create_test_user dev@test.com staff dev          # 개발진 토큰 (조회·수정·삭제만)
```
각각 마지막 줄의 `eyJ...` 토큰을 복사해 두기 📋 (30분 지나면 같은 명령으로 다시 받기)

## 3. 서버 켜고 Swagger

```bash
uv run fastapi dev app/main.py --port 8005
```
1. http://localhost:8005/docs → 🔓 **Authorize** → 토큰 붙여 넣기
2. **먼저 환자를 한 명 등록**해 두기 (의료인 토큰으로 `POST /api/v1/patients`). 환자가 있어야 다른 API를 테스트할 수 있어요
   ```json
   { "name": "김환자", "age": 45, "gender": "M", "phone_number": "01012345678" }
   ```
3. 내 API → Try it out → Execute. 아직 TODO면 `500`이 정상!

> ⚠️ 8000번은 수업 서버라 꼭 `--port 8005`
> 💡 **터미널은 두 개!** 하나는 서버 전용(켜 둔 채로 두기), 하나는 명령어용(`create_test_user`, `git` 등).
> 서버가 돌고 있는 터미널에 명령어를 치면 실행되지 않아요. 서버를 `Ctrl + C` 로 끄면 Swagger에 `Failed to fetch` 가 떠요.
> VS Code 터미널 오른쪽 위 **+** 버튼, 맥 터미널은 `Cmd + T` 로 새 탭

## 4. 올리기

```bash
git branch                                # * day06-이니셜
git status                                # 내 담당 파일만 바뀌었는지
git add app
git commit -m "feat: [이니셜] 기능 이름"
git push -u origin day06-이니셜
```
GitHub → Compare & pull request → base **`day06`** 확인 → 체크리스트 + Swagger 캡처 붙이고 Create

---

## 담당별 상세

### 🔵 BSH 배성현 · 진료기록 등록 (X-ray 업로드)
오늘의 핵심 기능이에요. JSON이 아니라 **폼 + 파일**(multipart)로 받아요. 받는 칸은 이미 다 만들어 뒀어요.

- `services/medical_record_service.py` → `create` (주석의 순서 1~4 그대로)
- `apis/medical_records.py` → `create_medical_record`

확인할 것 (의료인 토큰):
- 폼 칸 채우고 `xray_image`에 아무 `.png`/`.jpg` 파일 선택 → **201**, 응답에 `xray_image_url`
- 그 주소를 브라우저에 `http://localhost:8005/media/xray-images/...` 로 넣으면 **이미지가 보임** 👀
- 같은 `chart_number`로 한 번 더 → **409**
- 없는 `patient_id`(예: 999) → **404**
- `.gif`나 `.txt` 파일 → **400**
- 개발진 토큰으로 → **403**
- 404·409·400이 났을 때 `media/xray-images/` 폴더에 파일이 **늘지 않았는지**도 확인!

🔍 생각해 볼 것: 파일 저장(3번)을 중복 확인(2번)보다 먼저 하면 어떤 문제가 생길까요? 4번에서 실패하면 왜 파일을 지워야 할까요?

### 🟣 JYJ 조연주 · 환자 목록
- `repositories/patient_repository.py` → `get_list` (조건 4개 붙이는 쿼리)
- `services/patient_service.py` → `get_list` (한 줄)
- `apis/patients.py` → `get_patients` (한 줄)

확인할 것: 환자를 3명쯤 등록해 두고
- `name`에 `김` → 이름에 김이 들어간 환자만
- `gender` `F` → 여성만 / `min_age` 30, `max_age` 60 → 그 사이만
- `min_age` 60, `max_age` 30 → **422** (이건 이미 만들어져 있음)

### 🟢 LYJ 이예지 · 환자 상세 + 진료기록 상세
지난번처럼 결과가 바로 보이는 기능이에요 ✨ 특히 진료기록 상세에서 **X-ray 주소를 브라우저에 붙이면 사진이 떠요!**

- `services/patient_service.py` → `get_detail` (한 줄!)
- `services/medical_record_service.py` → `get_detail` (404 처리 3줄)
- `apis/patients.py` → `get_patient` / `apis/medical_records.py` → `get_medical_record`

확인할 것:
- `GET /patients/1` → **200**, `GET /patients/999` → **404**
- 진료기록 상세는 성현님 등록이 합쳐진 뒤에 테스트돼요. 그 전까지는 `GET /medical-records/1` → **404**가 정상!
- ⚠️ 이번엔 **서비스 파일까지** 꼭 채우기! (지난번에 서비스가 빠져서 500이 났어요 🙏)

### 🟡 SJS 서준식 · 환자 정보 수정 + 진료기록 목록
환자 수정은 지난번 **"내 정보 수정"과 똑같은 모양**이에요 👍

- `services/patient_service.py` → `update` / `apis/patients.py` → `update_patient`
- `schemas/medical_records.py` → `shorten_symptoms` (100자 넘으면 자르고 `...`)
- `services/medical_record_service.py` → `list_by_patient` / `apis/medical_records.py` → `get_patient_medical_records`

확인할 것:
- `PATCH /patients/1` body `{"name": "김수정"}` → 이름만 바뀌고 `updated_at`이 채워짐
- `{"phone_number": "123"}` → **422** / 없는 환자 → **404**
- `GET /patients/1/medical-records` → 진료기록이 없으면 `[]` (빈 목록), **없는 환자면 404**
- 100자 넘는 증상은 성현님 등록이 합쳐진 뒤에 확인돼요
