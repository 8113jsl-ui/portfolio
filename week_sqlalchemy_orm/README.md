# SQLAlchemy ORM

> SQLAlchemy 모델 정의부터 `Depends` 세션 주입, 중복 처리와 조회까지 회원 API를 단계별로 만든 실습

수업에서 배운 내용은 [NOTES.md](NOTES.md)에 있습니다.

## 문제 정의

PyMySQL로 API를 만들면 함수마다 연결을 열고, SQL 문자열을 쓰고, 커밋하고, 닫는 코드가 반복됩니다. 닫기를 빠뜨리거나 중복 입력 에러를 처리하지 않으면 서버 오류(500)로 이어집니다.

## 해결

- **모델 = 테이블**: `Base`를 상속한 클래스로 테이블을 정의하고 `create_all()`로 만들었습니다. (`01`)
- **컬럼 옵션**: `unique`, `nullable`, `default`, `comment`, `ForeignKey`를 써 보고 기본값이 들어가는지 출력했습니다. `default=datetime.now`처럼 함수 자체를 넘겨 저장할 때마다 시각이 정해지게 했습니다. (`01/models_example.py`)
- **세션 주입**: `get_db()`가 `yield`로 세션을 빌려주고 `finally`에서 닫습니다. API 함수는 `Depends(get_db)`로 받기만 합니다. (`02`)
- **중복 처리**: `IntegrityError`를 잡아 `rollback()`한 뒤 409로 응답합니다. (`04`)
- **응답 모델**: `response_model=UserOut`과 `from_attributes=True`로 ORM 객체를 그대로 반환합니다. (`04`)
- **주소 순서**: `/users/search`를 `/users/{user_id}`보다 먼저 선언해, "search"를 숫자 id로 해석하는 422를 막았습니다. (`04`)

## 설계도

```mermaid
flowchart LR
    C(["클라이언트"]) -->|JSON| V["UserCreate<br/>Pydantic 검증"]
    V -->|형식 오류| E422["422"]
    V --> API["API 함수"]
    G["get_db()<br/>SessionLocal → yield → close"] -->|"Depends"| API
    API --> S["Session<br/>add · commit · refresh · query"]
    S <--> DB[("MySQL<br/>users2")]
    S -->|IntegrityError| R["rollback → 409"]
    S -->|없는 회원| E404["404"]
    S --> O["UserOut<br/>from_attributes"] -->|200 / 201| C
```

### 엔드포인트 (`04_read_users`)

| 메서드 | 주소 | 내용 |
|---|---|---|
| POST | `/users/` | 회원 입력 (201, 중복이면 409) |
| GET | `/users/?skip=0&limit=10` | 목록, 페이지 나누기 |
| GET | `/users/search?username=` | 이름으로 1명 찾기 (없으면 404) |
| GET | `/users/{user_id}` | id로 1명 조회 (없으면 404) |

## 정량 성과

코드는 그대로 두고 DB 연결만 메모리 SQLite로 바꿔 요청을 보낸 결과입니다. (MySQL에서 잰 값이 아닙니다)

| 요청 | `02_create_depends` | `04_read_users` |
|---|---|---|
| 새 회원 입력 | 200 | 201 |
| 같은 username으로 다시 입력 | **500** | **409** |
| email 빠뜨림 | 422 | 422 |
| `?skip=1&limit=1` | - | 200, 두 번째 회원 1명 |
| 없는 회원 조회 (id · 이름) | - | 404 |
| id 자리에 `abc` | - | 422 |

`02`에는 중복 처리가 없어 500이 나고, `04`에서 `IntegrityError` 처리를 넣어 409로 바뀝니다.

## 기술 스택

Python, FastAPI, SQLAlchemy, Pydantic, PyMySQL, MySQL

## 파일 구성

| 파일 | 내용 |
|---|---|
| `01_model_create_all/main.py` | DB 연결, `User` 모델, `create_all` |
| `01_model_create_all/models_example.py` | 컬럼 옵션과 외래키, 기본값 확인 스크립트 |
| `02_create_depends/main.py` | `get_db` + `Depends`로 회원 입력 |
| `04_read_users/main.py` | `sessionmaker`, 중복 409, 목록·검색·단건 조회 |
| `NOTES.md` | 수업 정리 |

실습마다 테이블을 `users`, `users1`, `users2`로 나눠 서로 영향을 주지 않게 했습니다.

## 실행 방법

```bash
pip install fastapi uvicorn sqlalchemy pymysql cryptography
```

MySQL에서 데이터베이스를 먼저 만듭니다.

```sql
CREATE DATABASE fastapi_db;
```

각 `main.py`의 `DATABASE_URL`에 있는 `YOUR_PASSWORD`를 본인 값으로 바꾼 뒤 실행합니다. (비밀번호는 커밋하지 않습니다)

```bash
cd 04_read_users
uvicorn main:app --reload
# http://127.0.0.1:8000/docs 에서 직접 호출
```
