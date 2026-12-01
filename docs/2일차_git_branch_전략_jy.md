# 2일차 Git 브랜치 전략 — JJY (정재영, 조장)

> Git Flow와 GitHub Flow 개념 정리는 SJS·BSH 파트에 있으니, 여기서는 **두 전략 비교**와 **우리 조가 실제로 쓸 전략**을 정리한다.

---

## 1. 두 전략 한눈에 비교

| 기준 | Git Flow | GitHub Flow |
|---|---|---|
| 상시 브랜치 | `main`, `develop` | `main` 하나 |
| 작업 브랜치 시작점 | `develop` | `main` |
| 병합 경로 | feature → develop → release → main | 작업 브랜치 → PR → main |
| 배포 | release 브랜치에서 준비한 뒤 정해진 시점에 | main에 병합하면 바로 |
| 긴급 수정 | `hotfix/*` (main → main + develop) | 일반 작업 브랜치와 같은 흐름 |
| 장점 | 역할이 분명하고 여러 버전을 동시에 관리하기 좋음 | 단순해서 배우기 쉽고 PR 리뷰가 중심이 됨 |
| 단점 | 브랜치가 많고 절차가 길다 | 버전 여러 개를 동시에 유지하기 어렵다 |
| 맞는 팀 | 출시 일정이 있는 앱·라이브러리, 큰 팀 | 웹 서비스, 소규모 팀, 자주 배포하는 팀 |

비유하면 Git Flow는 **주방 → 시식대 → 포장대 → 매장**이고, GitHub Flow는 **주방 → 검수 한 번 → 바로 매장**이다.

---

## 2. 우리 조가 고른 전략

### GitHub Flow + Git Flow의 "부모/자식 feature" 구조

```
main ── day02(부모, 그날 종합본) ─┬─ day02-JJY ─┐
                                ├─ day02-BSH ─┤
                                ├─ day02-SJS ─┼─ PR → day02 ─ 전체 테스트 ─ PR → main
                                ├─ day02-LYJ ─┤
                                └─ day02-JYJ ─┘
```

![하루 브랜치 흐름](image/00.oz_mafia_daily_branch_flow.png)

### 이렇게 고른 이유

1. **5명 소규모 팀이고 출시 일정이 없다.** 매일 그날 과제를 끝내면 된다. `develop`, `release`, `hotfix`까지 나누면 배보다 배꼽이 커진다. 그래서 기본 틀은 단순한 **GitHub Flow**로 간다.
2. **그런데 main에 바로 넣기엔 불안하다.** 다섯 명 결과물이 하나씩 main에 들어가면, 중간에 하나라도 깨졌을 때 main이 망가진다. 그래서 그날 결과물을 먼저 **부모 브랜치(`day02`)에 모으고**, 서버를 띄워 전체 테스트를 한 뒤에 main으로 보낸다.
3. 이 "부모 브랜치에 모았다가 main으로" 구조가 Git Flow의 **부모 feature / 자식 feature** 방식과 같다. 자식은 부모로만 PR을 보내고, main에는 부모 하나만 들어간다.

즉 **절차는 GitHub Flow처럼 가볍게, 안전장치는 Git Flow에서 한 층만 빌려 왔다.**

---

## 3. 브랜치 이름 규칙

| 역할 | 규칙 | 예시 |
|---|---|---|
| 부모 (그날 종합본) | `day일차` (소문자, 두 자리) | `day02`, `day03` |
| 자식 (각자 작업) | `day일차-성이름이니셜` (하이픈 + **대문자**) | `day02-JJY`, `day02-BSH` |

| 팀원 | 이니셜 |
|---|---|
| 정재영 (조장) | `JJY` |
| 배성현 | `BSH` |
| 서준식 | `SJS` |
| 이예지 | `LYJ` |
| 조연주 | `JYJ` |

- **일차 번호**다. 날짜(12/02)가 아니다.
- **성까지 붙인다.** 이예지·조연주는 이름만 쓰면 둘 다 `yj`라서 겹친다.
- **이니셜은 대문자로만.** Git은 대소문자를 구분하지만 맥은 파일 이름의 대소문자를 구분하지 않는다. `day02-JJY`와 `day02-jjy`가 같이 생기면 꼬인다.
- **`/` 대신 `-`를 쓴다.** Git은 브랜치를 파일로 저장한다. `day02`라는 파일이 있으면 `day02/JJY`를 만들려고 같은 이름의 폴더를 만들 수 없어서 `cannot lock ref ... exists` 에러가 난다(직접 테스트해서 확인함). 하이픈을 쓰면 `day02`와 `day02-JJY`가 서로 다른 파일이라 문제없고, `git branch` 목록에서도 그날 것끼리 모여 보인다.
- ⚠️ `JJY`(정재영)와 `JYJ`(조연주)는 글자 순서만 다르다. merge 전에 compare 이름을 한 번 더 확인한다.

---

## 4. 하루 흐름

| 단계 | 누가 | 할 일 |
|---|---|---|
| ① 부모 만들기 | 조장 | `main`에서 `day02` 분기 → 그날 과제 뼈대 커밋 → push |
| ② 자식 만들기 | 각자 | `main` pull → `git switch day02` → `git switch -c day02-이니셜` |
| ③ 작업 | 각자 | 작업 → 커밋 → push → PR (**base `day02` ← compare `day02-이니셜`**) |
| ④ 종합본 | 조장 | 리뷰(Approve) 후 한 명씩 `day02`에 merge |
| ⑤ main 반영 | 조장 | 서버 띄워 전체 테스트 → PR (**base `main` ← compare `day02`**) → merge |
| ⑥ 마무리 | 다 같이 | `git switch main` → `git pull` (다음 날 출발선) |

```bash
# 팀원 (② ~ ③)
git switch main
git pull                     # day02가 생겼다는 소식도 같이 받아 옴
git switch day02             # 원격 day02를 따라가는 로컬 브랜치 자동 생성
git switch -c day02-BSH      # 내 브랜치 만들고 이동
# 작업
git add .
git commit -m "feat: BSH 유저 생성 API"
git push -u origin day02-BSH
```

---

## 5. 지킬 것

- `main`과 부모 브랜치(`day02`)에 **직접 push 금지.** 항상 PR로 넣는다. (부모를 만들 때 조장이 넣는 뼈대 커밋만 예외)
- **부모 브랜치는 조장 1명만 만든다.** 팀원이 `git switch -c day02`로 또 만들면 이름만 같은 다른 브랜치가 생긴다.
- 자식 브랜치는 `git switch -c`로 만든다. `git branch -c`는 원격 연결 설정까지 복사해서 자식이 `origin/부모`에 연결돼 버린다.
- PR을 만든 직후 제목 아래 `wants to merge into ○○`에서 ○○가 `day02`인지 확인한다.
- merge 방식은 **Create a merge commit**으로 고정한다. 누가 어떤 커밋을 했는지 기록이 그대로 남는다.
- 커밋 전에 `git status`로 `.DS_Store`, `.env`, 테스트 파일이 끼지 않았는지 본다.

---

## 6. 실제로 겪은 문제와 교훈 (11/30 ~ 12/01)

| 있었던 일 | 원인 | 교훈 |
|---|---|---|
| 팀원 PR이 부모가 아니라 `main`으로 바로 merge됨 | PR의 base 기본값이 `main`인데 바꾸지 않음 | PR 만든 뒤 `into ○○` 문구 확인 |
| 자식 브랜치가 엉뚱한 원격 브랜치에 연결됨 | `git branch -c`로 만들어서 설정까지 복사됨 | `git switch -c` 사용, `git branch -vv`로 확인 |
| `docs/branch-rules/jy` 브랜치가 안 만들어짐 | 부모 이름 뒤에 `/`를 붙임 | 부모·자식은 하이픈으로 잇기 |
| `.DS_Store`가 main까지 올라감 | `git add .`이 맥 시스템 파일까지 담음 | `.gitignore`에 `.DS_Store` 추가, 커밋 전 `git status` |
| push 때 비밀번호를 물어보고 실패 | GitHub는 터미널 push에 계정 비밀번호를 안 받음 | SSH 키 등록 후 remote를 SSH 주소로 |

---

## 참고

- 주니어 개발자의 현업에서 배운 Git Flow — velog.io/@myoungji-kim/git-flow
- 사례로 이해하는 GitHub Flow — heropy.dev/p/6hdJi6
- 오즈코딩스쿨 Day03·Day04 Git 수업 노트
