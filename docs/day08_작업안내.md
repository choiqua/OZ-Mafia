# day08 작업 안내 · 프론트 화면 연결 + 앱 실행화면 캡처 🖥️

> 오늘은 코드보다 **화면**이에요! 프론트(`static/`)를 우리 API에 연결하는 건 조장이 끝내 뒀어요
> 각자 자기 화면을 직접 눌러 보고 **캡처 이미지만 GitHub 웹에서 업로드** + PR에 이해 체크 답 쓰면 끝
> 문서(`docs/8일차_앱_실행화면.md`) 글은 조장이 올라온 캡처를 보고 써요
> 오늘도 **Docker 필요** (DB)

## 0. 오늘 내 할 일 (먼저 확인!)

| 담당 | 브랜치 | 고칠 곳 | 할 일 | 상태 |
|---|---|---|---|---|
| 정재영 JJY | `day08` (직접) | `static/` 7곳, `docs/8일차_앱_실행화면.md` 전체 | 프론트 ↔ API 연결, 브라우저 자동 테스트 32개, 관리자 화면 캡처, 팀원 캡처 보고 문서 글 작성 | ✅ |
| 배성현 BSH | 웹 업로드 → `day08-BSH` | `docs/image/day08/BSH_*.png` | **회원** 화면 8개 캡처 업로드 + PR 이해 체크 | ✅ 캡처 8장 (`day08` 직접 커밋, PR·이해 체크 없음) |
| 서준식 SJS | 웹 업로드 → `day08-SJS` | `docs/image/day08/SJS_*.png` | **환자** 화면 5개 캡처 업로드 + PR 이해 체크 | ✅ 캡처 5장 (`day08` 직접 커밋, PR·이해 체크 없음) |
| 이예지 LYJ | 웹 업로드 → `day08-LYJ` | `docs/image/day08/LYJ_*.png` | **진료기록 · AI 예측** 화면 5개 캡처 업로드 + PR 이해 체크 | ✅ 캡처 4장 (`day08` 직접 커밋, PR·이해 체크 없음, 파일 이름은 조장이 규칙대로 변경) |

> 다 끝나면 상태 칸만 ✅로 바꾸고 할 일 내용은 그대로 둬요
> ⚠️ 오늘은 **코드·문서 수정 없이 이미지만** 올려요. 터미널 git(add, commit, push)은 안 써도 돼요
> ⚠️ 캡처 파일 이름 앞에 꼭 내 이니셜 (`SJS_01_patient_create.png`) → 이름이 겹치면 덮어써져요
> 기여도: 캡처 업로드 + 이해 체크 답 = A, 캡처만 = B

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
```
> 이 브랜치는 **오늘 화면을 내 컴퓨터에서 띄우기 위한 것**이에요. 여기서 커밋·push는 안 해요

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

## 3. 캡처하는 법

1. 화면을 누르고 캡처 (맥 `Cmd + Shift + 4` → 영역 선택, 윈도우 `Win + Shift + S`)
2. 파일 이름을 `이니셜_번호_화면.png`로 바꾸기 (예: `SJS_01_patient_create.png`, `SJS_02_patient_list.png`)
3. 화면마다 **어떤 API가 불렸는지** 메모해 두기 → PR에 적어요

💡 **어떤 API가 불리는지 직접 보는 법**: 브라우저에서 `F12`(맥 `Cmd + Option + I`) → **Network** 탭 → 버튼 누르기 → 목록에 `patients` 같은 줄이 생겨요. 눌러 보면 메서드·주소·상태 코드, 보낸 값(Payload), 받은 값(Response)이 다 보여요

## 4. 올리기 (GitHub 웹, 터미널 필요 없음)

1. GitHub 레포 → 왼쪽 위 브랜치 버튼에서 **`day08`** 선택
2. `docs` → `image` → `day08` 폴더로 들어가기
3. 오른쪽 위 **Add file → Upload files** → 캡처 파일들을 끌어다 놓기
4. 맨 아래 Commit changes에서
   - 메시지: `docs: [이니셜] 8일차 앱 실행화면 캡처`
   - **"Create a new branch for this commit and start a pull request"** 선택 → 브랜치 이름 `day08-이니셜`
   - **Propose changes** 클릭
5. PR 화면이 뜨면 base가 **`day08`**인지 확인 (main 아님!)
6. PR 양식에 채우기
   - 무엇을 했나요: 올린 캡처 목록
   - 이유 한 줄씩: 캡처마다 `SJS_01 → POST /patients (201)`처럼 **화면 = API** 한 줄씩
   - **이해 체크 5문제** 답 (맨 아래)
7. Create pull request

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
- 예측 버튼을 두 번 눌러도 결과가 1줄로 유지되면 "저장된 결과 재사용"이 동작하는 거예요 → PR에 적어 주면 👍

---

## 이해 체크 5문제 (PR에 답 적기 ✍️)

과제 조건: AI 도구를 써도 되지만 **API 연결 과정을 모든 팀원이 이해**해야 해요. 이게 그 증거라서 꼭 써 주세요! `docs/8일차_앱_실행화면.md` 1장 표를 보고 내 말로 한두 줄

1. 로그인할 때 프론트가 원래 보내던 값과 우리 API가 받는 값은 어떻게 달랐나요?
2. 성별이 `male`/`female` vs `M`/`F`로 안 맞았어요. 프론트를 고치는 방법과 API를 고치는 방법 중 우리는 왜 프론트를 고쳤을까요?
3. refresh token은 어디에 저장되고, 서버로 어떻게 보내질까요? (힌트: 자바스크립트가 직접 안 보내요)
4. 화면의 등록 시간이 9시간 늦게 보였던 이유는?
5. 내 담당 화면에서 버튼 하나를 골라, 누르면 어떤 API(메서드 + 주소)가 불리는지 Network 탭으로 확인해서 적어 보세요

---

더 찾아볼 키워드: fetch API, JSON vs FormData, HttpOnly 쿠키, 브라우저 개발자도구 Network 탭, UTC와 KST(시간대), SPA(한 페이지 앱) 라우팅
