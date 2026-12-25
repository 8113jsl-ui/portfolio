# 수업 정리: SQLAlchemy ORM (12/1 ~ 12/2)

수업 녹음을 다시 들으며 정리한 노트입니다. 폴더 구성과 실행 방법은 [README.md](README.md)에 있습니다.

## 한눈에 보기

| 날짜 | 배운 것 |
|---|---|
| 12/1(화) | ORM 개념, 모델 = 클래스·테이블 매핑, 엔진·Base·`create_all`, 컬럼 옵션, ForeignKey, Session으로 add/commit/refresh |
| 12/2(수) | ORM 복습(커넥션 풀·metadata), 세션과 Depends·`get_db`, 스레드 풀 관점, 회원 등록 API, SessionMaker 비교, 409·페이징·404/422 |

## 12/1: ORM 입문과 모델 만들기

### ORM은 SQL을 감싼 것
- ORM은 **Object Relational Mapping**이에요. 파이썬 쪽에서는 이렇게 짝을 지어요.
  - 테이블 ↔ **모델(클래스)**
  - 컬럼 ↔ 클래스 **속성**
  - 행(row) ↔ **인스턴스(객체)**
- 그래서 `User(...)` 객체 하나를 만들어 `add` → `commit`하면 INSERT 한 번, 회원 한 명이 돼요.
- PyMySQL에서는 `execute("INSERT ... VALUES (%s, %s)")`를 직접 썼는데, ORM은 **쿼리를 없앤 게 아니라 대신 만들어서 실행해 주는(캡슐화한)** 거예요. 그래서 PyMySQL로 SQL을 먼저 써 본 다음에 ORM을 배우는 순서였어요.
- 장점은 객체지향 코드라 읽기 쉽고, DB 종류가 바뀌어도 드라이버만 바꾸면 코드 대부분이 그대로라는 점이에요. 단점은 안에서 어떤 SQL이 도는지 모르고 쓰게 된다는 것이라, 문제가 생기면 결국 SQL 기초로 풀어야 해요.
- 패키지 역할도 나눠서 기억했어요. `sqlalchemy`는 ORM 라이브러리, `pymysql`은 실제로 통신하는 **드라이버**, `cryptography`는 MySQL 8 인증 방식 때문에 필요해요.

### 모델 정의와 create_all
- 순서는 고정이에요: **DB URL → `create_engine` → `Base` → 모델 클래스 → `Base.metadata.create_all(bind=engine)`** → [01_model_create_all/main.py](01_model_create_all/main.py)
- `Base`를 상속한 클래스만 SQLAlchemy가 "테이블로 만들 모델"로 알아봐요. `__tablename__`이 없으면 에러가 나요.
- DB URL은 `mysql+pymysql://계정:비밀번호@호스트:포트/DB명` 형태예요. 비밀번호가 들어가니까 실제로는 코드에 쓰지 않고 `os.getenv`·`.env`로 빼야 해요.
- DB 자체는 ORM이 만들어 주지 않아서 `setup.sql`로 먼저 만들어 두고, 서버를 띄운 뒤 `SHOW TABLES;`, `DESCRIBE users;`로 테이블이 생겼는지 확인했어요.
- 컬럼 옵션: `primary_key`, `index`(검색을 빠르게), `unique`(중복 금지), `nullable=False`(NOT NULL), `default`, `comment`(컬럼 설명을 DB에 남김). MySQL에서는 `String`에 **길이가 꼭 있어야** 해요.
- auto increment는 INSERT가 실패해도 번호가 소진돼서 중간이 비어도 정상이에요. 목적은 순서가 아니라 **겹치지 않는 값**이에요.

### 외래키와 세션으로 데이터 넣기
- 부모 `parents`, 자식 `members` 테이블을 만들고 자식에 `ForeignKey("parents.id")`를 달았어요. 문자열은 클래스 이름이 아니라 **`테이블명.컬럼명`**이에요.
- 부모가 없으면 자식은 고아가 되니까 **부모를 먼저 INSERT**해야 해요.
- `default=datetime.now`처럼 **함수 자체를 넘겨야** INSERT할 때마다 현재 시각이 들어가요. `datetime.now()`로 호출해서 넣으면 서버가 뜬 시각으로 고정돼요.
- 데이터는 `SessionLocal()`로 세션을 만들고 `add` → `commit` → `refresh` 순서로 넣었어요. `refresh`를 하면 DB가 만든 id를 객체로 다시 읽어 와요. 넣지 않은 `is_active`가 `True`로 나오는 걸 보고 default가 동작하는 것도 확인했어요.
- PyMySQL과 SQLAlchemy는 둘 중 하나를 고르는 게 아니라 **둘 다** 할 줄 알아야 한다는 이야기도 들었어요. Java의 JPA·Hibernate도 같은 방식이라고 해요.

## 12/2: 세션, Depends, 그리고 실무형 API

### 아침 복습
- 엔진은 **커넥션 풀**을 운영해요. 연결을 미리 만들어 두고 돌려쓰기 때문에 어제 코드에 `close`가 없었어요.
- `create_engine`을 호출한 시점에는 아직 접속하지 않고, `create_all` 같은 첫 DB 작업에서 실제로 접속해요.
- `Base.metadata`는 등록된 모델(테이블) 목록을 들고 있는 저장소예요.
- `create_all`은 **테이블이 이미 있으면 아무것도 하지 않아요.** 모델에 컬럼을 추가해도 기존 테이블은 바뀌지 않아요. 상품 과제의 질문(`stock` 컬럼 추가)과도 연결돼요.

### 세션과 Depends
- **세션 = 파이썬 객체와 DB 사이의 작업 공간**이에요. `add`로 담아 두고 `commit`해야 DB에 확정되고, 그 전에는 `rollback`으로 취소할 수 있어요.
- `session.close()`는 연결을 끊는 게 아니라 **커넥션을 풀에 반납**하는 거예요.
- 여기서 말하는 세션은 로그인 세션(쿠키)과 이름만 같고, "DB 작업 공간"이라는 뜻이에요.
- `get_db`는 `try: yield db` / `finally: db.close()` 구조예요. 세션을 빌려주고(yield) 요청이 끝날 때까지 기다렸다가, 에러가 나도 `finally`에서 반드시 닫아요.
- `Depends(get_db)`는 **의존성 주입**이에요. FastAPI 앱은 혼자서는 DB 기능이 없고, 필요한 세션을 밖에서 꽂아 넣어 줘요. PyMySQL 때 쓰던 `with 연결 → cursor → execute → commit → close`가 이 코드에서는 사라졌어요.
- 요청 하나의 흐름: 요청 수신 → Pydantic 검증(`UserCreate`) → `get_db`로 세션 주입 → `add` → `commit` → `refresh` → 응답 → [02_create_depends/main.py](02_create_depends/main.py)
- `UserCreate`(Pydantic, 요청 검증)와 `User`(SQLAlchemy, 테이블)는 역할이 다른 모델이라는 것도 구분했어요.

### 스레드 관점으로 보기
- 요청 관점뿐 아니라 **스레드 관점**으로도 봐야 한다고 배웠어요. 메인 스레드는 주문만 받고, 실제 일은 **스레드 풀의 워커 스레드**가 하고, 세션은 그 워커 스레드에서 돌아요.
- 설치된 FastAPI의 `concurrency.py`, `routing.py`를 `.venv/Lib/site-packages`에서 열어 보는 시간이 있었어요. 읽기만 하고 고치면 안 돼요.
- 이 내용이 다음에 배울 비동기와 이어지고, 면접에서 세션·동시성·캐싱·미들웨어를 많이 묻는다고 해요.

### SessionMaker와 실무 표준 형태
- 함수마다 세션을 직접 만들고 닫는 방식은 흐름이 눈에 보여서 공부에는 좋지만, 같은 코드가 반복되고 `try/finally`도 직접 써야 해요.
- **실무에서는 `sessionmaker` + `get_db` + `Depends`**를 함께 써요 → [04_read_users/main.py](04_read_users/main.py)
- 중복 아이디로 INSERT하면 `IntegrityError`가 나요. 이걸 잡아서 `rollback`한 뒤 **409**로 알려 줘요.
- 응답은 `response_model=UserOut`과 `from_attributes=True`로 ORM 객체를 그대로 돌려줘요.
- 목록 조회는 `order_by(...).offset(skip).limit(limit).all()`이에요. 이게 **페이지네이션**의 원리예요. 21명을 10명씩 보여 주면 3페이지가 돼요.
- 상태 코드 구분:
  - **404**: 형식은 맞는데 DB를 찾아보니 데이터가 없음
  - **422**: 요청 형식이 틀림(필수 쿼리 누락, id 자리에 문자 등). FastAPI 검증 단계에서 걸려요.
- 마무리 과제는 같은 구조로 상품 API를 AI 없이 직접 풀어 보는 거였어요. 아직 풀지 않아서 이 폴더에는 올리지 않았어요.

## 기억해 둘 말
- "ORM은 쿼리를 없앤 게 아니라 캡슐화한 것이다."
- "실무에서는 Depends 방식, 직접 세션을 여닫는 건 흐름을 보는 학습용이다."
- "422는 요청 형식이 틀린 것, 404는 DB에 없는 것. 구분해서 말할 수 있어야 한다."
