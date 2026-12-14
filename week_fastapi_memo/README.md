# FastAPI 메모 앱

> 첫 FastAPI 서버에서 시작해 MySQL 메모 CRUD → 회원가입·로그인 → 사용자별 메모 → 화면 연결 → 예외 처리까지 6단계로 완성

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 문제 정의

메모 앱을 웹으로 제공하려면
1. 주소(URL)마다 다른 결과(JSON, HTML)를 돌려주는 서버가 필요하고,
2. 서버를 껐다 켜도 메모가 남도록 DB에 저장해야 하며,
3. 여러 사람이 쓰면 **로그인한 사람의 메모만** 보이고 고칠 수 있어야 합니다.

## 해결

| LAB | 해결한 것 | 핵심 코드 |
|---|---|---|
| 0 | 주소 → 함수 연결, JSON·HTML 응답 | `@app.get`, `TemplateResponse` |
| 1 | DB 저장과 CRUD | 모델·스키마 분리, `Depends(get_db)`, 부분 수정, 404 |
| 2 | 회원가입·로그인 | bcrypt 해시, `SessionMiddleware`, `request.session` |
| 3 | 내 메모만 다루기 | `ForeignKey("users.id")`, `get_current_user`, `filter(Memo.user_id == user.id)` |
| 4 | 화면에서 API 호출 | JavaScript `fetch` + `response.ok` |
| 5 | 실패해도 안전하게 | 중복 가입 400, `rollback` + 500, 비로그인 303 리다이렉트 |

## 설계도

```mermaid
flowchart LR
    B[브라우저<br/>home.html · memos.html] -->|fetch JSON| A[FastAPI]
    A -->|SessionMiddleware| S[(세션 쿠키<br/>username)]
    A -->|Depends get_current_user| U[현재 사용자]
    A -->|Depends get_db| D[SQLAlchemy 세션]
    D --> DB[(users · memo)]
    A -->|TemplateResponse| B
```

```mermaid
erDiagram
    users ||--o{ memo : "작성"
    users {
        int id PK
        varchar_100 username UK
        varchar_200 email
        varchar_512 hashed_password
    }
    memo {
        int id PK
        varchar_100 title
        varchar_1000 content
        int user_id FK
    }
```

### 엔드포인트 (LAB 5 기준)

| 메서드 | 주소 | 설명 | 실패 시 |
|---|---|---|---|
| POST | `/signup` | 회원가입 (비밀번호는 bcrypt 해시로 저장) | 중복 400, 저장 실패 500 |
| POST | `/login` | 로그인, 세션에 username 저장 | 401 |
| POST | `/logout` | 세션에서 username 제거 | — |
| GET | `/memos/` | 내 메모 목록 화면 | 비로그인 303 → `/` |
| POST | `/memos/` | 메모 생성 (`user_id` 자동 저장) | 401 |
| PUT | `/memos/{id}` | 내 메모 부분 수정 | 남의 메모·없는 id 404 |
| DELETE | `/memos/{id}` | 내 메모 삭제 | 남의 메모·없는 id 404 |

## 정량 성과

12/13에 SQLite + `TestClient`로 다시 실행해 확인했습니다.

| 항목 | 결과 |
|---|---|
| 완성한 LAB | 6개 중 6개 (LAB 0 도전과제 3만 미작성) |
| 실행 확인한 요청 | 6개 LAB, 45개 요청이 의도한 상태 코드로 응답 |
| 권한 검사 | 다른 사용자가 내 메모 삭제 시도 → 404 (LAB 3~5) |
| 고친 버그 | 중복 가입 시 서버 에러(LAB 2~4) → LAB 5에서 400으로 처리 |
| 남은 버그 | LAB 4 삭제·로그아웃 버튼 `ReferenceError` 2건 → [STUDY.md](STUDY.md#2-막혔던-곳과-실수) |

## 기술 스택

Python, FastAPI, Jinja2, SQLAlchemy, MySQL(PyMySQL) / SQLite, passlib(bcrypt), Starlette SessionMiddleware, JavaScript `fetch`

## 파일 구성

| 경로 | 내용 |
|---|---|
| `lab0_start/` | 첫 FastAPI 앱, 홈 화면에 오늘 날짜 |
| `lab1_db/` | 메모 CRUD (MySQL) |
| `lab2_login/` | 회원가입·로그인·로그아웃·`/me` |
| `lab3_memo/` | 사용자별 메모, 목록 템플릿 |
| `lab4_ui/` | 화면에서 `fetch`로 API 호출 |
| `lab5_final/` | 예외 처리, 리다이렉트 |

템플릿은 **내가 수정한 파일만** 포함했습니다. 수업에서 제공된 나머지 템플릿(`lab1`·`lab2`의 `home.html` 등)과 점검 스크립트(`check_lab.py`)는 포함하지 않았습니다.

## 실행 방법

```bash
pip install fastapi uvicorn jinja2 sqlalchemy pymysql "passlib[bcrypt]" itsdangerous

# LAB 2~5: 기본 DB가 SQLite(memo.db)라 MySQL 없이 실행됨
# 단, 이 저장소에 없는 템플릿(예: lab5의 memos.html)이 필요한 화면은 수업 자료의 templates/ 를 함께 둬야 함
# API만 확인할 때는 /docs 에서 호출하면 됨
cd lab3_memo
uvicorn main:app --reload
# http://127.0.0.1:8000/docs

# LAB 1: MySQL에 my_memo_app DB 필요
cd lab1_db
$env:DATABASE_URL = "mysql+pymysql://DB_USER:YOUR_PASSWORD@localhost:3306/my_memo_app?charset=utf8mb4"
uvicorn main:app --reload
```
