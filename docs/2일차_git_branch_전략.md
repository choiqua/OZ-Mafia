# 2일차 Git 브랜치 전략

> OZ-Mafia 조 종합본 · 1장 Git Flow (BSH·SJS) · 2장 GitHub Flow (BSH·SJS) · 3장 비교와 우리 조 전략 (JJY)
> 각자 정리한 원본: `2일차_git_branch_전략_sh.md`(BSH), `2일차_js.md`(SJS), `2일차_git_branch_전략_jy.md`(JJY)

## 0. 브랜치와 브랜치 전략

- **브랜치**: 코드의 독립된 작업 공간. 다른 사람 작업에 영향을 주지 않고 내 작업을 진행할 수 있다.
- **브랜치 전략**: 브랜치를 언제, 어떤 용도로 만들고 어떻게 병합할지 정한 팀의 규칙.
- 효과
    - 여러 개발자가 서로 영향을 주지 않고 동시에 작업할 수 있다.
    - 브랜치가 기능·이슈 단위로 대응되어 작업 추적이 쉽다.
    - 버전 단위로 관리되어 배포가 안정적이고, 문제가 생기면 되돌리기(rollback)가 쉽다.

---

## 1. Git Flow — [BSH · SJS]

역할별로 브랜치를 세분화하고, 정해진 일정에 맞춰 새 버전을 출시하는 체계적인 전략.

### 브랜치 종류

| 브랜치 | 역할 | 분기 → 병합 |
|---|---|---|
| `main` | 실제 사용자에게 배포된 기록을 남기는 기준 브랜치 (배포 시 `v1.0` 같은 태그) | - |
| `develop` | 다음 버전을 위해 개발 중인 코드를 모으는 통합 브랜치 | - |
| `feature/*` | 새 기능 개발 | `develop` → `develop` |
| `release/*` | 출시 준비, QA, 버그 수정 | `develop` → `main` + `develop` |
| `hotfix/*` | 배포 후 긴급 버그 수정 | `main` → `main` + `develop` |

### 흐름

1. `develop`에서 `feature/login` 분기 → 개발 후 `develop`에 병합
2. 출시 시점에 `release/1.0` 분기 → QA와 마무리
3. `main`에 병합하고 `v1.0` 태그를 붙여 배포 (`develop`에도 반영)
4. 운영 중 버그가 생기면 `main`에서 `hotfix/*` 분기 → 수정 후 `main` + `develop`에 병합

### 장단점

- **장점**: 역할이 분명하고 안정적이다. 변경 이력과 릴리스 단계가 구분되어 여러 버전을 동시에 관리하기 좋다.
- **단점**: 브랜치 종류와 병합 경로가 많아 작은 변경도 절차가 길어진다. 잦은 배포에는 무겁다.
- **맞는 곳**: 모바일 앱, 라이브러리, 정해진 출시 일정이 있는 제품

---

## 2. GitHub Flow — [BSH · SJS]

기본 브랜치(`main`)와 작업 브랜치 두 가지만으로 운영하는 단순하고 빠른 전략.

### 규칙

- `main`은 항상 배포 가능한 상태로 유지한다.
- 모든 작업은 최신 `main`에서 새 브랜치를 만들어 진행한다.
- 작업이 끝나면 Pull Request(PR)를 열어 코드 리뷰를 받는다.
- 승인되면 `main`에 병합하고 바로 배포한다.

### 흐름

1. 최신 `main`에서 `feature/cart` 브랜치 생성
2. 로컬에서 작업·커밋 후 원격 저장소에 push
3. PR 생성 → 팀원 리뷰와 논의
4. 검토·테스트가 끝나면 `main`에 병합 → 즉시 배포
5. 작업 브랜치 삭제

### 장단점

- **장점**: 구조가 단순해 진입 장벽이 낮다. PR 중심의 코드 리뷰 문화가 자리 잡고, 기능 단위로 빠르게 배포하고 피드백을 받을 수 있다.
- **단점**: 여러 버전을 동시에 유지보수하기 어렵다. 테스트 자동화가 부실하면 위험하다.
- **맞는 곳**: 웹 서비스, 소규모 팀, 팀 프로젝트, CI/CD 환경

---

## 3. 비교와 우리 조 전략 — [JJY]

### 3.1 한눈에 비교

| 기준 | Git Flow | GitHub Flow |
|---|---|---|
| 상시 브랜치 | `main`, `develop` | `main` 하나 |
| 작업 브랜치 시작점 | `develop` | `main` |
| 병합 경로 | feature → develop → release → main | 작업 브랜치 → PR → main |
| 배포 | release 브랜치에서 준비한 뒤 정해진 시점에 | main에 병합하면 바로 |
| 긴급 수정 | `hotfix/*` (main → main + develop) | 일반 작업 브랜치와 같은 흐름 |
| 맞는 팀 | 출시 일정이 있는 앱·라이브러리, 큰 팀 | 웹 서비스, 소규모 팀, 자주 배포하는 팀 |

비유하면 Git Flow는 **주방 → 시식대 → 포장대 → 매장**이고, GitHub Flow는 **주방 → 검수 한 번 → 바로 매장**이다.

### 3.2 우리가 고른 전략: GitHub Flow + "부모/자식" 한 층

```
main ── day02(부모, 그날 종합본) ─┬─ day02-JJY ─┐
                                ├─ day02-BSH ─┤
                                ├─ day02-SJS ─┼─ PR → day02 ─ 전체 테스트 ─ PR → main
                                ├─ day02-LYJ ─┤
                                └─ day02-JYJ ─┘
```

![하루 브랜치 흐름](image/00.oz_mafia_daily_branch_flow.png)

1. **5명 소규모 팀이고 출시 일정이 없다.** 매일 그날 과제를 끝내면 된다. `develop`, `release`, `hotfix`까지 나누면 배보다 배꼽이 커진다. 그래서 기본 틀은 **GitHub Flow**다.
2. **그래도 main에 바로 넣기엔 불안하다.** 다섯 명 결과물이 하나씩 main에 들어가면, 하나라도 깨졌을 때 main이 망가진다. 그래서 그날 결과물을 **부모 브랜치(`day02`)에 먼저 모으고**, 서버를 띄워 전체 테스트를 한 뒤 main으로 보낸다.
3. 이 구조는 Git Flow의 **부모 feature / 자식 feature** 방식에서 한 층만 빌려 온 것이다. 자식은 부모로만 PR을 보내고, main에는 부모 하나만 들어간다.

절차는 GitHub Flow처럼 가볍게, 안전장치는 Git Flow에서 한 층만 빌렸다.

### 3.3 브랜치 이름 규칙

| 역할 | 규칙 | 예시 |
|---|---|---|
| 부모 (그날 종합본) | `day일차` (소문자, 두 자리) | `day02`, `day05` |
| 자식 (각자 작업) | `day일차-성이름이니셜` (하이픈 + **대문자**) | `day02-JJY`, `day02-BSH` |

| 팀원 | 이니셜 |
|---|---|
| 정재영 (조장) | `JJY` |
| 배성현 | `BSH` |
| 서준식 | `SJS` |
| 이예지 | `LYJ` |
| 조연주 | `JYJ` |

- 날짜(12/02)가 아니라 **일차 번호**를 쓴다.
- **성까지 붙인다.** 이예지·조연주는 이름만 쓰면 둘 다 `yj`라서 겹친다.
- **이니셜은 대문자로만.** 맥은 파일 이름의 대소문자를 구분하지 않아서 `day02-JJY`와 `day02-jjy`가 같이 생기면 꼬인다.
- **`/` 대신 `-`.** Git은 브랜치를 파일로 저장해서, `day02`가 있으면 `day02/JJY`를 만들 수 없다(`cannot lock ref ... exists`).
- ⚠️ `JJY`(정재영)와 `JYJ`(조연주)는 글자 순서만 다르다. merge 전에 한 번 더 확인한다.

### 3.4 하루 흐름

| 단계 | 누가 | 할 일 |
|---|---|---|
| ① 부모 만들기 | 조장 | `main`에서 `day02` 분기 → 그날 과제 뼈대 커밋 → push |
| ② 자식 만들기 | 각자 | `main` pull → `git switch -c day02-이니셜 origin/day02` |
| ③ 작업 | 각자 | 작업 → 커밋 → push → PR (**base `day02` ← compare `day02-이니셜`**) |
| ④ 종합본 | 조장 | 리뷰 후 한 명씩 `day02`에 merge |
| ⑤ main 반영 | 조장 | 서버 띄워 전체 테스트 → PR (**base `main` ← compare `day02`**) → merge |
| ⑥ 마무리 | 다 같이 | `git switch main` → `git pull` (다음 날 출발선) |

```bash
# 팀원 (② ~ ③)
git switch main
git pull                                  # day02가 생겼다는 소식도 같이 받아 옴
git switch -c day02-BSH origin/day02      # 부모를 출발점으로 내 브랜치 만들고 이동
# 작업
git status                                # 내 파일만 바뀌었는지 확인
git add app
git commit -m "feat: [BSH] 유저 생성 API"
git push -u origin day02-BSH
```

### 3.5 지킬 것

- `main`과 부모 브랜치에 **직접 push 금지.** 항상 PR로 넣는다. (부모를 만들 때 조장의 뼈대 커밋만 예외)
- **부모 브랜치는 조장 1명만 만든다.** 팀원이 `git switch -c day02`로 또 만들면 이름만 같은 다른 브랜치가 생긴다.
- 자식은 `git switch -c`로 만든다. `git branch -c`는 원격 연결 설정까지 복사해서 자식이 `origin/부모`에 연결돼 버린다.
- PR을 만든 직후 `wants to merge into ○○`에서 ○○가 부모 브랜치인지 확인한다.
- merge 방식은 **Create a merge commit**으로 고정한다. 누가 어떤 커밋을 했는지 그대로 남는다.
- 커밋 전에 `git status`로 `.DS_Store`, `.env`, 테스트 파일이 끼지 않았는지 본다.

### 3.6 실제로 겪은 문제와 교훈 (11/30 ~ 12/01)

| 있었던 일 | 원인 | 교훈 |
|---|---|---|
| 팀원 PR이 부모가 아니라 `main`으로 바로 merge됨 | PR의 base 기본값이 `main`인데 바꾸지 않음 | PR 만든 뒤 `into ○○` 확인 |
| 자식 브랜치가 엉뚱한 원격 브랜치에 연결됨 | `git branch -c`로 만들어 설정까지 복사됨 | `git switch -c` 사용, `git branch -vv`로 확인 |
| `docs/branch-rules/jy` 브랜치가 안 만들어짐 | 부모 이름 뒤에 `/`를 붙임 | 부모·자식은 하이픈으로 잇기 |
| `.DS_Store`가 main까지 올라감 | `git add .`이 맥 시스템 파일까지 담음 | `.gitignore`에 추가, 커밋 전 `git status` |
| push 때 비밀번호를 물어보고 실패 | GitHub는 터미널 push에 계정 비밀번호를 안 받음 | SSH 키 등록 또는 `gh auth login` |

---

## 참고

- 주니어 개발자의 현업에서 배운 Git Flow — velog.io/@myoungji-kim/git-flow
- 사례로 이해하는 GitHub Flow — heropy.dev/p/6hdJi6
- 오즈코딩스쿨 Day03·Day04 Git 수업 노트
