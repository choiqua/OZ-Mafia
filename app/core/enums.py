from enum import StrEnum

# DB에는 멤버 "이름"(M, PENDING, MEDICAL …)이 저장되고, 파이썬에서는 "값"("male", "pending" …)으로 비교한다
# day4_example / day5_example 과 같은 이름·값으로 맞춤


class Gender(StrEnum):
    """성별 (users, patients 공용)"""

    # 요구사항 정의서가 "성별(M / F)"라서 API 값도 M / F (day4_example은 male/female)
    M = "M"
    F = "F"


class UserRole(StrEnum):
    """유저 권한"""

    PENDING = "pending"  # 권한 부여 대기 (가입 직후 기본값)
    STAFF = "staff"  # 폐렴 추적 관련 데이터 CRUD 허용
    ADMIN = "admin"  # 전체 데이터 CRUD 허용


class Department(StrEnum):
    """유저 부서"""

    MEDICAL = "medical team"  # 의료진
    DEV = "developer"  # 개발팀
    RESEARCH = "researcher"  # 연구진
