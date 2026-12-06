# day05 작업 안내 · User API 🔐

> 설계서: `docs/4일차_USER_API_설계.md` · 각자 맡은 **`[이니셜]` 블록 안의 `TODO`만** 채우면 끝!
> 블록 밖은 절대 건드리지 않기 (다섯 명이 같은 파일을 고치기 때문에 블록 밖을 고치면 충돌 나요)

## 담당

| 담당 | 기능 | 고칠 곳 (`TODO [이니셜]` 검색) |
|---|---|---|
| 배성현 BSH | 회원가입 + 로그인 + 비밀번호·휴대폰 검증 | `schemas/users.py`, `services/user_service.py`, `apis/users.py` |
| 조연주 JYJ | 관리자 회원 목록(검색·필터) + 권한 변경 | `apis/admin.py`, `services/user_service.py`, `repositories/user_repository.py` |
| 이예지 LYJ | 내 정보 조회 + 회원 탈퇴 | `apis/users.py`, `services/user_service.py` |
| 서준식 SJS | 내 정보 수정 | `apis/users.py`, `services/user_service.py` |
| 정재영 JJY | 공통 뼈대, 토큰 재발급, 로그아웃, 비밀번호 변경 | 완료 ✅ |

> 3일차 md 보완은 선택! 하실 분은 오늘 브랜치(`day05-이니셜`)에서 같이 올려 주세요.

---

## 1. 준비 (한 번만, 한 줄씩)

Docker Desktop 먼저 켜기 🐳

```bash
git switch main
git branch                          # * main 확인
git pull
git switch -c day05-이니셜 origin/day05   # 예: git switch -c day05-LYJ origin/day05
git branch                          # * day05-이니셜 확인
uv sync                             # 새 패키지(argon2, pyjwt) 설치
```

`.env` 파일 만들기 + 비밀키 한 줄 추가 (`.env`는 Git에 없는 파일이라 각자 만들어야 해요)

맥:
```bash
cp .env.example .env            # 이미 있으면 이 줄은 건너뛰기
echo 'SECRET_KEY=oz-mafia-local-secret-key-0123456789abcdef' >> .env
```

윈도우 PowerShell (⚠️ `echo >>` 쓰지 말기! 파일 글자가 깨져요):
```powershell
Copy-Item .env.example .env     # 이미 있으면 이 줄은 건너뛰기
Add-Content .env "SECRET_KEY=oz-mafia-local-secret-key-0123456789abcdef"
Get-Content .env                # 마지막 줄에 SECRET_KEY 가 보이면 OK
```

```bash
docker compose up -d mysql
uv run alembic upgrade head
uv run alembic current              # 4c6c5b3aef18 (head) 나오면 OK
```

> ⚠️ `upgrade`에서 에러가 나면 `docker compose down -v` → `docker compose up -d mysql` → 다시 `upgrade head`
> 🚫 `alembic revision` 은 치지 않기!

## 2. 테스트 준비: 내 토큰 만들기

회원가입·로그인이 아직 안 끝났어도 이걸로 바로 테스트할 수 있어요.

```bash
uv run python -m app.dev.create_test_user                       # 일반 유저(staff) 토큰
uv run python -m app.dev.create_test_user admin@test.com admin  # 관리자 토큰 (JYJ 필수)
```
마지막 줄에 나오는 긴 글자(`eyJ...`)가 토큰이에요. 복사해 두기 📋

## 3. 서버 켜고 Swagger로 테스트

```bash
uv run fastapi dev app/main.py --port 8005
```
1. 브라우저에서 http://localhost:8005/docs 열기
2. 오른쪽 위 🔓 **Authorize** → 토큰 붙여 넣기 → Authorize → Close
3. 내 API 펼치기 → **Try it out** → **Execute**
4. 아직 TODO 상태면 `500`이 나오는 게 정상. 다 채우고 저장하면 서버가 자동으로 다시 켜져요
5. 성공 화면(초록 200/201/204)을 캡처해서 PR에 붙이기 📸

서버 끄기: 터미널에서 `Ctrl + C`

> 📌 우리 조는 **8005번 포트**로 통일! 8000번은 수업 실습 서버가 쓰고 있어서 `Address already in use` 에러가 나요.
> `--port 8005` 를 빼먹으면 8000으로 켜지니까 꼭 붙이기
> 그래도 `[Errno 48] Address already in use` (윈도우는 `10048`)가 나면 → 다른 터미널 탭에 켜 둔 서버를 `Ctrl + C` 로 끄기


## 4. 올리기

```bash
git branch                          # * day05-이니셜 확인
git status                          # 내 담당 파일만 빨간색인지 확인
git add app
git commit -m "feat: [이니셜] 기능 이름"     # 예: feat: [LYJ] 내 정보 조회 + 회원 탈퇴
git push
```
GitHub에서 **Compare & pull request** → base가 **`day05`** 인지 확인 → 본문 체크리스트 전부 체크 → Create

---

## 담당별 상세

### 🔵 BSH 배성현 · 회원가입 + 로그인
제일 중요한 기능이에요. 다른 사람들은 지금 테스트용 토큰으로 버티는 중이라, 이게 들어가야 진짜 로그인이 돼요.

- `schemas/users.py` → `check_password`, `check_phone_number` (규칙: 설계서 1.4)
- `services/user_service.py` → `signup`, `login`
- `apis/users.py` → `signup`, `login` (refresh token은 **쿠키로**: `set_refresh_cookie` 사용)

확인할 것:
- 같은 이메일 두 번 가입 → 409
- 비밀번호 `abc` → 422
- 로그인 성공 → 응답 body에 `access_token`만 있고, 응답 헤더(Response headers)에 `set-cookie: refresh_token=...; HttpOnly`가 보임
- 로그인 후 `POST /users/token/refresh` Execute → 새 access_token (쿠키가 자동으로 실려 감)

🔍 생각해 볼 것: 로그인 실패 메시지를 "이메일이 없습니다" / "비밀번호가 틀립니다"로 나누면 왜 위험할까요?

### 🟣 JYJ 조연주 · 관리자 회원 목록 + 권한 변경
`apis/admin.py`는 연주님 혼자 쓰는 파일이라 다른 사람과 충돌 걱정 없어요 🙂

- `repositories/user_repository.py` → `get_list` (검색 + 부서 필터 쿼리)
- `services/user_service.py` → `get_users`, `change_role`
- `apis/admin.py` → `get_users`, `change_role`

**AI에게 물어볼 때는 아래 블록을 통째로 복사해서 붙여 넣으세요** (파일 3개 내용도 같이 붙여 넣기)

```text
FastAPI + SQLAlchemy 2.0(async) 프로젝트야. 아래 3개 파일에서 "TODO [JYJ]" 라고 적힌 함수의 몸통만 채워 줘.
규칙:
- "TODO [JYJ]" 가 있는 함수 안쪽만 고친다. 함수 이름, 매개변수, 데코레이터, import, 다른 함수는 절대 바꾸지 않는다.
- 새 파일을 만들지 않는다. 새 패키지를 설치하지 않는다.
- get_list: select(User).order_by(User.id) 에서 시작. search가 있으면 or_(User.email.contains(search), User.name.contains(search)), department가 있으면 User.department == department. 둘 다 있으면 AND.
- change_role: 회원이 없으면 HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")
- 답변은 고친 함수만, 파일별로 나눠서 보여 줘.
[여기에 apis/admin.py, services/user_service.py, repositories/user_repository.py 내용 붙여 넣기]
```

확인할 것 (관리자 토큰으로 Authorize):
- `GET /admin/users` 아무것도 안 넣고 Execute → 목록이 나옴
- search에 `admin` → admin@test.com만 나옴
- department에서 `developer` 선택 → 개발 부서만 나옴
- `PATCH /admin/users/{user_id}/role` → user_id `1`, body `{"role": "staff"}` → role이 바뀜
- 일반 유저 토큰으로 바꿔서 `GET /admin/users` → **403**이 나와야 정상!

### 🟢 LYJ 이예지 · 내 정보 조회 + 회원 탈퇴
결과가 바로 눈에 보이는 기능이에요. 화면에 내 정보가 딱 뜨는 순간이 재밌어요 ✨

- `apis/users.py` → `get_me` (사실 한 줄!), `withdraw`
- `services/user_service.py` → `withdraw` (이것도 한 줄!)

확인할 것:
- `GET /users/me` → 내 이메일·이름·권한이 나오고 **비밀번호는 안 나옴**
- `DELETE /users/me` → **204**
- 탈퇴 후 같은 토큰으로 `GET /users/me` → **401** (탈퇴했으니까!)
- 다시 테스트하려면 `uv run python -m app.dev.create_test_user` 로 토큰 새로 받기

🔍 생각해 볼 것: `get_me`에서 `me`를 그대로 return 했는데 왜 응답에 `hashed_password`가 안 나올까요? (힌트: `response_model`)

### 🟡 SJS 서준식 · 내 정보 수정
- `services/user_service.py` → `update_me`
- `apis/users.py` → `update_me`

확인할 것:
- body `{"department": "researcher"}` → 부서만 바뀌고 휴대폰은 그대로
- body `{"phone_number": "01055556666"}` → 휴대폰만 바뀜
- 관리자 계정의 휴대폰 번호로 바꾸려고 하면 → **409**
  (관리자 번호는 관리자 토큰으로 `GET /users/me` 해 보면 알 수 있어요)

📌 커밋 메시지 형식: `feat: [SJS] 내 정보 수정`
