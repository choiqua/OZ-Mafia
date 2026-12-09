# day08 작업 안내 · 프론트 화면 연결 + 앱 실행화면 캡처 🖥️

> 오늘은 코드보다 **화면**이에요! 프론트(`static/`)를 우리 API에 연결하는 건 조장이 끝내 뒀어요
> 각자 자기 화면을 직접 눌러 보고 캡처해서 `docs/8일차_앱_실행화면.md`의 내 칸을 채우면 끝
> 오늘도 **Docker 필요** (DB)

## 0. 오늘 내 할 일 (먼저 확인!)

| 담당 | 브랜치 | 고칠 곳 | 할 일 | 상태 |
|---|---|---|---|---|
| 정재영 JJY | `day08` (직접) | `static/` 7곳, 문서 1장·5장 | 프론트 ↔ API 연결, 브라우저 자동 테스트 32개, 관리자 화면 캡처 | ✅ (5장 캡처 ⬜) |
| 배성현 BSH | `day08-BSH` | `docs/8일차_앱_실행화면.md` 2장 + `docs/images/day08/BSH_*.png` | **회원** 화면 8개 캡처 + 동작 설명 | ⬜ |
| 서준식 SJS | `day08-SJS` | 같은 문서 3장 + `docs/images/day08/SJS_*.png` | **환자** 화면 5개 캡처 + 동작 설명 | ⬜ |
| 이예지 LYJ | `day08-LYJ` | 같은 문서 4장 + `docs/images/day08/LYJ_*.png` | **진료기록 · AI 예측** 화면 5개 캡처 + 동작 설명 | ⬜ |

> 다 끝나면 상태 칸만 ✅로 바꾸고 할 일 내용은 그대로 둬요
> ⚠️ 문서는 한 파일을 같이 써요. **내 장(2·3·4장) 밖은 건드리지 않기** → 그래야 합칠 때 충돌이 안 나요
> ⚠️ 캡처 파일 이름 앞에 꼭 내 이니셜 (`SJS_01_patient_create.png`) → 이름이 겹치면 덮어써져요

---

## 1. 준비 (한 줄씩)

Docker Desktop 먼저 켜기 🐳

```bash
git switch main
git pull
git switch -c day08-이니셜 origin/day08    # 예: git switch -c day08-SJS origin/day08
git branch                                # * day08-이니셜 확인
uv sync                                   # 새 패키지 없음, 금방 끝나요
docker compose up -d mysql
uv run alembic upgrade head               # 새 테이블 없음, (head) 확인만
mkdir -p docs/images/day08                # 캡처 넣을 폴더
```

서버 켜기 (터미널은 두 개! 하나는 서버 전용)

```bash
uv run fastapi run app/main.py --port 8005
```

브라우저에서 **http://localhost:8005/** (Swagger `/docs` 아니고 그냥 `/`!)

> 과제 안내에는 `fastapi run app/main.py`(8000번)로 나와 있어요. 수업 서버가 8000을 쓰고 있으면 8005로 켜요
> 어제 모델이 ResNet18(v2)로 바뀌어서 서버가 켜질 때 1~2초 더 걸릴 수 있어요

## 2. 계정 준비

화면에서 **회원가입**을 하면 처음엔 "승인 대기" 상태라 환자 화면에 못 들어가요. 승인은 이렇게 (두 번째 터미널):

```bash
uv run python -m app.dev.create_test_user 내가입한이메일 staff medical   # 의료인으로 승인
```

- 진료기록 등록은 **의료인(medical)** 만 돼요
- 관리자 화면을 보고 싶으면 `uv run python -m app.dev.create_test_user admin@test.com admin medical` (비밀번호 `Passw0rd!`)

## 3. 캡처 · 문서 쓰는 법

1. 화면을 누르고 캡처 (맥 `Cmd + Shift + 4` → 영역 선택, 윈도우 `Win + Shift + S`)
2. `docs/images/day08/이니셜_번호_이름.png`로 저장
3. 문서의 내 표 칸에 붙이기

```markdown
| `POST /patients` | ![환자 등록 폼](images/day08/SJS_01_patient_create.png) | 이름·나이·성별·전화번호를 넣고 등록을 누르면 POST /patients 가 불리고, "환자가 등록되었습니다" 알림 뒤 목록으로 이동 |
```

💡 **어떤 API가 불리는지 직접 보는 법**: 브라우저에서 `F12`(맥 `Cmd + Option + I`) → **Network** 탭 → 버튼 누르기 → 목록에 `patients` 같은 줄이 생겨요. 눌러 보면 보낸 값(Payload)과 받은 값(Response)이 다 보여요. "동작" 칸은 이걸 보고 쓰면 정확해요

## 4. 올리기

```bash
git branch                                # * day08-이니셜
git status                                # 내 문서 + 내 캡처만 바뀌었는지
git add docs
git commit -m "docs: [이니셜] 8일차 앱 실행화면 — 화면 이름"
git push -u origin day08-이니셜
```
GitHub → Compare & pull request → base **`day08`** 확인 (main 아님!) → PR 양식의 **이해 체크** 칸에 답 + Create

---

## 담당별 화면 목록

### 🔵 BSH 배성현 · 회원 (8개)
가입 → 로그인(대기자 화면) → 로그아웃 → 승인 후 로그인 → 내 정보 → 정보 수정 → 비밀번호 변경 → **탈퇴는 맨 마지막, 버릴 계정으로**

- 토큰 재발급은 화면이 따로 없어요. 로그인한 상태에서 `F12` → Application → Local Storage → `token` 지우고 새로고침 → 로그인이 유지되면 성공. Network 탭에 `token/refresh` 줄이 보이면 그걸 캡처!

### 🟡 SJS 서준식 · 환자 (5개)
등록 폼 → 목록 → 이름·성별 검색, 나이 필터 → 상세 → 수정 → **삭제는 맨 마지막**

- 환자는 3명 이상 넣어야 검색·필터 캡처가 잘 보여요 (남·녀 섞어서)

### 🟢 LYJ 이예지 · 진료기록 · AI 예측 (5개)
진료기록 등록(X-ray 미리보기 보이게) → 환자 상세의 진료기록 목록 → 진료기록 상세(X-ray 이미지) → **AI 예측 결과보기** → 결과 표

- 의료인 계정으로 로그인해야 등록돼요
- X-ray 사진은 단톡방 샘플 사진이나 아무 흉부 사진 (`.jpg`, `.png`)
- 예측 버튼을 두 번 눌러도 결과가 1줄로 유지되면 "저장된 결과 재사용"이 동작하는 거예요 → 동작 칸에 적어 주면 👍

---

## 이해 체크 5문제 (PR에 답 적기 ✍️)

과제 조건: AI 도구를 써도 되지만 **API 연결 과정을 모든 팀원이 이해**해야 해요. `docs/8일차_앱_실행화면.md` 1장 표를 보고 내 말로 한두 줄!

1. 로그인할 때 프론트가 원래 보내던 값과 우리 API가 받는 값은 어떻게 달랐나요?
2. 성별이 `male`/`female` vs `M`/`F`로 안 맞았어요. 프론트를 고치는 방법과 API를 고치는 방법 중 우리는 왜 프론트를 고쳤을까요?
3. refresh token은 어디에 저장되고, 서버로 어떻게 보내질까요? (힌트: 자바스크립트가 직접 안 보내요)
4. 화면의 등록 시간이 9시간 늦게 보였던 이유는?
5. 내 담당 화면에서 버튼 하나를 골라, 누르면 어떤 API(메서드 + 주소)가 불리는지 Network 탭으로 확인해서 적어 보세요

---

더 찾아볼 키워드: fetch API, JSON vs FormData, HttpOnly 쿠키, 브라우저 개발자도구 Network 탭, UTC와 KST(시간대), SPA(한 페이지 앱) 라우팅
