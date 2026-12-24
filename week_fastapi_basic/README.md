# FastAPI 기초

> FastAPI 라우팅, 경로·쿼리 매개변수, Pydantic 요청 검증을 메모리 저장소로 연습

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 문제 정의

웹 API는 주소마다 다른 자원을 돌려주고, 클라이언트가 보낸 값이 **형식에 맞는지 먼저 확인**해야 합니다.
요청 바디를 `dict`로 받으면 필드가 빠지거나 타입이 틀려도 함수 안까지 들어와서, 값마다 직접 검사해야 합니다.

## 해결

- 주소와 함수를 `@app.get/post/put/delete`로 연결하고, 자원 식별자는 **경로 매개변수**(`/items/{item_id}`), 목록 조건은 **쿼리 매개변수**(`?skip=0&limit=10`)로 나눴습니다.
- 요청 바디를 **Pydantic 모델**(`Item`, `Memo`, `UserSignup`, `Order`, `Todo`)로 받아 필수·선택·기본값을 선언하고, 형식 오류는 FastAPI가 422로 막게 했습니다.
- 없는 자원은 `HTTPException(404)`, 생성은 `status_code=201`로 상태 코드를 구분했습니다.
- 회원가입 응답에서는 비밀번호를 빼고 돌려줬습니다.

## 설계도

```mermaid
flowchart LR
    C[클라이언트 / docs] -->|"경로 /items/{item_id}"| R[FastAPI 라우터]
    C -->|"쿼리 ?skip=&limit="| R
    C -->|JSON 바디| P[Pydantic 모델 검증]
    P -->|형식 오류| E422[422 응답]
    P -->|통과| R
    R --> M[(메모리 저장소<br/>items_db dict / todo_db list)]
    R -->|없는 id| E404[404 HTTPException]
    R -->|성공| OK[200 / 201 JSON]
```

### 엔드포인트

| 파일 | 메서드 | 주소 | 내용 |
|---|---|---|---|
| step_01 | GET | `/`, `/about`, `/contact`, `/about_html` | HTML·JSON 응답, 실습 과제 |
| step_routing | GET | `/`, `/items/{item_id}`, `/users/{user_id}/items/{item_name}`, `/items/?q=` | 경로·쿼리 매개변수 |
| step_routing | POST · PUT · DELETE | `/items/`, `/items/{name}` | `Dict` 요청 바디 |
| step_pydantic | POST · GET · GET · PUT · DELETE | `/items/`, `/items/{item_id}` | `Item` 모델 CRUD, 404 |
| homework | POST | `/memos/` | 과제 1 메모 등록 |
| homework | POST | `/users/signup` | 과제 2 회원가입 (비밀번호 제외 응답) |
| homework | POST | `/orders/` | 과제 3 주문 금액·쿠폰 할인 계산 |
| homework | PUT | `/memos/{memo_id}` | 과제 4 메모 수정 |
| homework | POST · GET · GET | `/todos/`, `/todos/?skip=&limit=`, `/todos/{todo_id}` | 과제 5 할 일 등록·목록·상세 |

## 정량 성과

| 항목 | 결과 |
|---|---|
| 실습 파일 | 4개 |
| 작성한 엔드포인트 | 23개 (step_01 4, step_routing 7, step_pydantic 5, homework 7) |
| Pydantic 모델 | 6개 (`Item`, `Memo`, `UserSignup`, `Order`, `MemoUpdate`, `Todo`) |
| 과제 | step_01 4개 + homework 5개 작성 |
| 코드 검토로 찾은 문제 | 5건 → [STUDY.md](STUDY.md#2-막혔던-곳과-실수) |

## 기술 스택

Python, FastAPI, Pydantic, Jinja2

## 파일 구성

| 파일 | 내용 |
|---|---|
| `step_01/main.py` | 첫 FastAPI 앱, 실습 과제 4개 |
| `step_routing/main.py` | 경로·쿼리 매개변수, `List`·`Dict` 타입 |
| `step_pydantic/main.py` | Pydantic 모델 CRUD |
| `homework_pydantic/main.py` | Pydantic 과제 5개 |
| `STUDY.md` | 학습 노트: 배운 개념, 실수와 원인, 과제 답 |

`step_01`의 `templates/` 폴더(HTML)는 이 저장소에 포함되어 있지 않습니다.

## 실행 방법

```bash
pip install fastapi uvicorn jinja2
cd homework_pydantic        # 또는 step_01, step_routing, step_pydantic
uvicorn main:app --reload
# http://127.0.0.1:8000/docs 에서 직접 호출
```

DB가 필요 없고, 데이터는 서버를 재시작하면 초기화됩니다.
