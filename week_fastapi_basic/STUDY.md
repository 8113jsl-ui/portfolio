# 스터디 노트: FastAPI 기초 (라우팅 · 매개변수 · Pydantic)

FastAPI 첫 앱에서 시작해 경로·쿼리 매개변수, 요청 바디 타입, Pydantic 검증까지 연습하고, 과제 5개를 풀었습니다.
4개 `main.py`에 내가 쓴 코드와 주석, 과제 답을 근거로 정리했습니다. DB 없이 **메모리(리스트·딕셔너리)**에 저장하는 단계입니다.

| 순서 | 파일 | 한 일 |
|---|---|---|
| 1 | [step_01/main.py](step_01/main.py) | 첫 앱: HTML(`/`)·JSON(`/about`) 응답, 실습 과제 4개 |
| 2 | [step_routing/main.py](step_routing/main.py) | 경로 매개변수(단일·복수), `List[int]` 쿼리, `Dict` 요청 바디, GET·POST·PUT·DELETE |
| 3 | [step_pydantic/main.py](step_pydantic/main.py) | `Item` 모델로 바디 검증, 딕셔너리 저장소로 CRUD, 404 처리 |
| 4 | [homework_pydantic/main.py](homework_pydantic/main.py) | 과제 5개: 메모 등록, 회원가입(비밀번호 숨기기), 주문 금액 계산, 메모 수정, 할 일 관리 |

## 1. 배운 개념

### 앱과 라우팅
- `app = FastAPI()`가 서버 본체이고, `@app.get('/')` 아래 함수가 그 주소의 응답을 만듭니다. 내 주석: "가게가 하나 오픈됐다 (인스턴스 생성)"
- `dict`를 반환하면 JSON, `templates.TemplateResponse(request, 'home.html')`을 반환하면 HTML 화면입니다.

### 경로 매개변수
- `/items/{item_id}`의 `{item_id}`는 URL 일부를 변수로 받는 **식별자**입니다. `/items/1`과 `/items/2`는 서로 다른 자원입니다.
- 내 주석: "경로 매개변수는 기본적으로 str이다. → int로 캐스팅해줘야 한다". `step_routing`의 `read_item(item_id)`처럼 타입을 안 쓰면 문자열로 들어오고, `step_pydantic`에서는 `item_id: int`로 받아 자동 변환했습니다.
- `/users/{user_id}/items/{item_name}`처럼 경로 매개변수를 여러 개 둘 수 있습니다. 내 주석: 자원의 경로와 식별자로 위치를 찾는 것이 **RESTful** 방식

### 쿼리 매개변수와 고급 타입
- 경로에 없는 매개변수(`skip: int = 0, limit: int = 10`)는 `?skip=0&limit=10`으로 받습니다. 할 일 목록에서 `todo_db[skip: skip + limit]`로 **페이지 나누기**를 했습니다.
- `q: List[int] = Query([])`로 `?q=1&q=2`처럼 같은 이름의 값을 리스트로 받았습니다.
- `item: Dict`로 받으면 아무 JSON이나 들어오고 `item.get("name")`처럼 꺼내야 합니다. 이 다음 단계가 Pydantic 모델입니다.

### Pydantic 요청 바디 검증
```python
class Item(BaseModel):
    name: str                          # 필수
    description: Optional[str] = None  # 선택
    price: float                       # 필수
    tax: float = 0.1                   # 기본값
```
- 기본값이 없으면 필수, 있으면 선택입니다. 형식이 틀리면 함수에 들어오기 전에 422로 막힙니다.
- `item.model_dump()`로 모델을 `dict`로 바꿔 응답에 넣었습니다.
- 모델 상속: `class MemoUpdate(Memo): pass`로 같은 필드를 재사용했습니다.

### 상태 코드와 404
- `@app.post("/items/", status_code=201)`로 생성 성공 코드를 201로 지정했습니다.
- 없는 id는 `raise HTTPException(status_code=404, detail="Item not found")`로 응답합니다.
- `global next_id`로 함수 밖 변수를 올려 id를 1부터 매겼습니다. 저장소는 메모리라 **서버를 재시작하면 초기화**됩니다.

### 응답에서 민감한 값 빼기 (과제 2)
- 회원가입 요청에는 `password`가 있지만 응답 `user`에는 `username`, `email`, `age`, `marketing_agree`만 골라 넣었습니다.

## 2. 막혔던 곳과 실수

실행 기록이 남아 있지 않아, 아래는 **코드를 읽고 찾은 것**입니다.

| 파일 | 증상 | 원인 | 고치는 법 |
|---|---|---|---|
| homework 과제 5 | 없는 할 일을 조회해도 상태 코드가 **200**이고 바디에만 `{"error": ...}` | `return {"error": ...}`로 일반 응답을 돌려줌 | `raise HTTPException(status_code=404, detail=f"{todo_id}번 할 일이 없습니다.")` (step_pydantic에서 쓴 방식) |
| step_routing | `/items/1` 응답이 `{"item_id": "1"}` (문자열) | `read_item(item_id)`에 타입 힌트가 없음. 주석에 이 점을 적어 둠 | `item_id: int` |
| step_01 과제 4 | 과제는 "`/about`을 HTML로"였는데 `/about`은 JSON 그대로 두고 `/about_html`을 새로 만듦 | 기존 경로를 바꾸지 않고 새 경로로 작성 | 과제 의도대로라면 `/about`이 `about.html`을 반환하도록 변경 |
| step_01 | 이 폴더만으로는 `/`, `/about_html` 화면이 뜨지 않음 | `templates/home.html`, `templates/about.html`이 저장소에 없음 | 실행할 때 `templates/` 폴더를 함께 둠 |
| homework 과제 3 | 금액이 `float`라 `price * quantity * 0.1` 계산에 소수 오차가 생길 수 있음 | `price: float` | 원 단위면 `int`, 소수가 필요하면 `Decimal` |

## 3. 과제 답·실습 기록

### step_01 실습 과제
| 과제 | 내 답 |
|---|---|
| [과제 1] `/about` 메시지를 내 소개로 | 소개 문장으로 변경 |
| [과제 2] `/contact` 만들기 | `{"email": ..., "phone": ...}` 반환 (값은 자리표시자) |
| [과제 3] `home.html`을 고치면 서버 재시작 없이 바뀌나? | "서버를 다시 켜지 않아도, 새로고침하면 바뀐다. 이유: 템플릿 파일(HTML)은 요청이 올 때마다 디스크에서 파일을 다시 읽어 렌더링하기 때문이다." |
| [과제 4] `/about`을 HTML로 | `/about_html` 경로로 작성. `request.base_url`, `request.client`를 템플릿에 넘김 |

### homework_pydantic 과제 5개
| 과제 | 엔드포인트 | 작성 내용 |
|---|---|---|
| 1. 메모 등록 | `POST /memos/` | `title`, `content` 필수, `is_important: Optional[bool] = None` |
| 2. 회원가입 | `POST /users/signup` | 환영 메시지 + 비밀번호를 뺀 회원 정보 반환. `marketing_agree` 기본값 `False` |
| 3. 주문 금액 | `POST /orders/` | `총액 = price × quantity`, 쿠폰 `WELCOME10`이면 10% 할인, `final_price` 계산 |
| 4. 메모 수정 | `PUT /memos/{memo_id}` | 경로 매개변수 + 요청 바디를 함께 받음. `MemoUpdate(Memo)` 상속 |
| 5. 할 일 관리 | `POST /todos/`, `GET /todos/`, `GET /todos/{todo_id}` | 리스트를 DB처럼 사용. 새 id는 `len(todo_db) - 1`, 목록은 `skip`·`limit`, 상세는 범위 검사 |

- 과제 5의 id 계산은 주석으로 "원소 1개일 때 → 0, 2개일 때 → 1, ..."처럼 표로 풀어 확인했습니다.

## 4. 다음에 할 것
- 과제 5 상세 조회를 `HTTPException(404)`로 바꾸기
- 과제 2를 `response_model`(비밀번호 없는 응답 모델)로 바꿔서, 직접 골라 담지 않아도 빠지게 하기
- `Field(min_length=..., ge=...)`로 값의 범위까지 검증하기 (과제 3의 `quantity`가 0 이하인 경우 등)
- 메모리 저장소를 MySQL로 바꾸는 단계는 [week_fastapi_mysql](../week_fastapi_mysql/STUDY.md)에서 이어서 학습
