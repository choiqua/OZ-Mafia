# Final Step · 프로젝트 과정 총정리 (LYJ)

##1. Team Rule 정의
# 6조 - 마피아 룰북

## 해야할것
1. 빠질거면 전날까지는 공유하기
2. 작업시에는 카메라, 마이크, 화면공유 키기.
3. 월수금 수업 끝나고 1시간 같이 작업 (필참) 
  - 오늘할일 오늘 끝내기
4. 모르는거 있으면 그때그때 물어보기 (뒷북 금지)

## 하지 말아야 할 것
1. 혼자 해결하려고 하지 말기.
2. 비 적극적 참여
3. 겐세이 놓지 않기
4. 반말하지 않기
5. 단답 금지
6. 발광커튼 사용 금지
7. 혼잣말 하지않기


##2. 사용자 요구사항 정의 

강사님이 준 요구사항 정의서를 읽고 해석하는 쪽이었다. 우리 조는 요구사항마다 붙은 번호(`REQ-USER-001` 같은)를 설계 문서의 API 제목에 그대로 달았다. 회원 9개, 환자 5개, 진료기록 3개, 예측 2개, 모두 19개다. 이렇게 하면 "이 API가 어느 요구사항 때문에 있는지"를 코드 리뷰 중에도 바로 찾을 수 있다.

요구사항끼리 부딪히는 곳도 찾았다. 회원 탈퇴는 "즉시 삭제"(하드 삭제)인데 ERD의 `xray_images.uploader_id`는 NOT NULL이었다. 그대로면 X-ray를 올린 의료진은 탈퇴할 수 없다. 우리는 `uploader_id`를 NULL 허용 + `ON DELETE SET NULL`로 바꿔 회원은 지우고 환자 진료기록은 남겼고, 바꾼 이유를 설계 문서에 적었다.

다음 프로젝트에서는 요구사항을 직접 써야 함.

#3. API 명세서 작성

구현보다 설계 문서를 먼저 썼다. 문서에는 다음을 넣었다.

- API 목록 표: REQ 번호, 메서드, 경로, 로그인 필요 여부, 권한
- 공통 규칙: JWT 정책(access 30분 / refresh 7일 HttpOnly 쿠키), 권한, Enum 값, 입력값 검증, 공통 에러 응답
- API별 요청·응답 예시와 에러 코드 (400 / 401 / 403 / 404 / 409 / 422)
- 코드 구조와 담당 분배

#4. Git & Github Branch 전략 구성

Git Flow와 GitHub Flow를 조원들이 나눠 조사하고, 조장이 비교해서 우리 조 전략을 정했다.

```
main ── dayNN(부모, 그날 종합본) ─┬─ dayNN-JJY ─┐
                                ├─ dayNN-BSH ─┼─ PR → dayNN ─ 전체 테스트 ─ PR → main
                                ├─ dayNN-SJS ─┤
                                └─ dayNN-LYJ ─┘
```
- 각자 결과물이 main에 바로 들어가지 않게 부모 브랜치에 먼저 모은다. 서버를 띄워 전체 테스트를 한 뒤 main으로 보낸다
- 이름 규칙: `day05`, `day05-LYJ`처럼 하이픈 + 대문자 이니셜. `/`를 쓰면 `day05`가 있을 때 `day05/LYJ`를 만들 수 없고, 맥은 대소문자를 구분하지 않아서 대문자로 통일

#5. 프로젝트 세팅

| 항목 | 선택 | 이유 |
|---|---|---|
| 패키지 관리 | uv (`uv sync`, `uv add`는 조장만) | `uv.lock`으로 다섯 명 환경을 똑같이 맞춤 |
| DB | MySQL 8.0 컨테이너 | 각자 설치하면 버전·설정이 달라짐 |
| 마이그레이션 | Alembic (`revision`은 조장만) | 여러 명이 revision을 만들면 순서가 꼬임 |
| 포트 | 8005 | 8000은 수업 서버와 겹침 |
| 설정 | `.env` (`.gitignore`에 포함) | DB 비밀번호가 레포에 올라가지 않게 |

4일차에 모델 5개를 만들고 초기 마이그레이션을 한 번에 생성했다. ERD를 코드로 옮기다 ERD 자체의 오류 2곳(users.id 타입과 FK 타입 불일치, SET NULL인데 NOT NULL)을 찾아 고쳤다.
- 우리 조는 Doker 사용

#6. API 및 AI 워커 코드 작성 후 Branch 전략을 통한 코드 병합

1. 조장이 `main`에서 부모 브랜치를 만들고 공통 뼈대를 커밋 담당 함수 자리에 `TODO [이니셜]` 주석을 달아 둠
2. 작업안내 문서(`docs/dayNN_작업안내.md`)에 각자 담당 API, 고칠 파일, 테스트 방법, 이해 체크 문제 작성
3. 각자 자식 브랜치에서 자기 `TODO` 칸만 채워 PR을 올리기
4. 조장이 리뷰하고 부모 브랜치에 한 명씩 merge하기
5. 서버를 띄워 전체를 확인한 뒤 `dayNN → main` PR을 올리고 기여도 문서 작성

#7. 아키텍처 설계 및 적용


```
브라우저 (static/ HTML·JS)
   │ fetch, Authorization: Bearer <access token>
   ▼
FastAPI (app/main.py, /api/v1)
   ├─ apis/          라우터: 주소, 권한 Depends, 응답 모델
   ├─ services/      규칙: 404·409 판단, 처리 순서
   ├─ repositories/  쿼리: select / insert / delete (SQLAlchemy async)
   ├─ models/        테이블 설계도 5개
   └─ worker/model.py  폐렴 예측 모델 (서버 안에서 서빙)
   ▼
MySQL 8.0 (컨테이너)        media/ (X-ray 이미지 파일)
```

#8. 도커 인프라 관련 파일 작성

`docker-compose.yml`에 FastAPI와 MySQL 두 서비스를 정의했다.

- MySQL: `mysql:8.0`, 데이터는 `mysql_volume`에 보관, 계정·비밀번호는 `.env`에서 주입, `mysqladmin ping`으로 healthcheck
- FastAPI: `/healthcheck`로 상태 확인, `static`·`media` 볼륨, MySQL에 의존(`depends_on`)

실제 개발 중에는 `docker compose up -d mysql`로 DB만 컨테이너로 띄우고 서버는 각자 `uv run fastapi dev`로 실행했다. FastAPI용 `app/Dockerfile`은 아직 비어 있어서 서버까지 컨테이너로 띄우는 건 배포 단계에서 채워야 한다.

# 참조
- 조장님꺼 보고 Command+C -> Command+V 하고 다시 앍어봤다. 감사합니다 조장님. 다음 프로젝트때 제발 다시 만나요ㅠㅠ