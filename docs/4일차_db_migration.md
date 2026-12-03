# 3일차 DB 모델 작성 및 마이그레이션

> OZ-Mafia 조 · ERD: [dbdiagram](https://dbdiagram.io/d/ai_health_assignment-69d5f55f808962968443c041)

## 담당 (4일차 `day04`에서 진행)

| 모델 파일 | 테이블 | 담당 |
|---|---|---|
| `app/models/users.py` | `users` | 정재영 (JJY) |
| `app/models/patients.py` | `patients` | 조연주 (JYJ) |
| `app/models/medical_records.py` | `medical_records` | 서준식 (SJS) |
| `app/models/xray_images.py` | `xray_images` | 이예지 (LYJ) |
| `app/models/ai_analysis_results.py` | `ai_analysis_results` | 배성현 (BSH) |

- 각자 `day04-이니셜` 브랜치에서 자기 모델 파일 작성 → push → PR (`into day04`)
- PR 설명란에 **내가 정한 컬럼 2개를 골라 왜 그 타입·제약으로 했는지 한 줄씩** 쓰기
- `app/models/__init__.py` 정리와 **마이그레이션 생성·실행은 조장 1명만** (여러 명이 돌리면 마이그레이션 순서가 갈라짐)
- main에는 조장이 ERD와 대조해 검증한 최종본을 merge (각자 작성한 기록은 PR에 남음)

## 사용한 데이터베이스


## 마이그레이션 과정

```bash
# (조장이 실행한 명령어와 결과를 여기에)
```

## DB Viewer로 확인한 스키마

<!-- 스크린샷: docs/image/ 에 저장 후 ![설명](image/파일명.png) -->

