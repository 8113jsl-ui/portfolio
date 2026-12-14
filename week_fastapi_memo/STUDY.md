# 스터디 노트: FastAPI 메모 앱 (LAB 0 ~ LAB 5)

FastAPI로 첫 웹 서버를 띄우는 것(LAB 0)에서 시작해, MySQL 메모 CRUD(LAB 1), 회원가입·로그인(LAB 2), 사용자별 메모(LAB 3), 화면 연결(LAB 4), 예외 처리(LAB 5)까지 진행했습니다.
LAB 0은 11/25, LAB 1~5는 12/08에 작성했습니다. 아래 내용은 각 `main.py`·템플릿에 **내가 채운 코드와 주석**, 그리고 **SQLite로 다시 실행해 본 결과**를 근거로 정리했습니다.

| LAB | 파일 | 한 일 |
|---|---|---|
| 0 | [lab0_start/main.py](lab0_start/main.py), [home.html](lab0_start/templates/home.html) | JSON(`/about`)·HTML(`/`) 응답, 경로·쿼리 매개변수, 도전과제 `/health`, 오늘 날짜 표시 |
| 1 | [lab1_db/main.py](lab1_db/main.py) | `Memo` 모델·스키마 3개, `get_db`, 메모 생성·목록·수정·삭제, 없는 id는 404 |
| 2 | [lab2_login/main.py](lab2_login/main.py) | `SessionMiddleware`, bcrypt 해시·검증, `User` 모델, 회원가입·로그인·로그아웃·`/me` |
| 3 | [lab3_memo/main.py](lab3_memo/main.py), [memos.html](lab3_memo/templates/memos.html) | `user_id` 외래 키, `get_current_user`, **내 메모만** 조회·수정·삭제, Jinja2 `for…else` |
| 4 | [lab4_ui/main.py](lab4_ui/main.py), [home.html](lab4_ui/templates/home.html), [memos.html](lab4_ui/templates/memos.html) | `fetch`로 로그인·회원가입·메모 추가·수정·삭제·로그아웃 연결 |
| 5 | [lab5_final/main.py](lab5_final/main.py), [home.html](lab5_final/templates/home.html) | 중복 가입 400, commit 실패 시 rollback + 500, 비로그인 리다이렉트, 상태 코드별 화면 처리 |

## 1. 배운 개념

### 라우팅과 매개변수 (LAB 0)
- `@app.get("/about")`로 주소와 함수를 연결하고, `dict`를 반환하면 JSON이 됩니다. HTML은 `templates.TemplateResponse(request, "home.html", {...})`로 돌려줍니다.
- `/hello/{name}`의 `name`은 **경로 매개변수**, 경로에 없는 `age`는 `?age=20`으로 받는 **쿼리 매개변수**입니다. `age: int | None = None`이라 생략할 수 있고, `?age=abc`면 422가 납니다 (실행해서 확인).
- 과제 외에 `"월화수목금토일"[d.weekday()]`로 요일까지 만들어 `today`로 넘겼습니다.

### 모델(테이블)과 스키마(JSON)는 다르다 (LAB 1)
- `Memo(Base)`는 DB 테이블, `MemoCreate`(둘 다 필수)·`MemoUpdate`(둘 다 선택)·`MemoOut`(응답)은 HTTP로 오가는 JSON입니다.
- `get_db`는 `SessionLocal()`을 만들어 `yield`로 빌려주고, `finally`에서 `close()`합니다. 라우트는 `Depends(get_db)`로 받습니다.
- 생성은 `add → commit → refresh`(refresh 해야 `id`가 채워짐), 수정은 `None`이 아닌 값만 바꾸는 **부분 수정**, 없는 id는 `HTTPException(404)`.
- 삭제 뒤에 남긴 내 주석: *"delete 뒤에는 db.refresh()가 필요 없음! (이미 삭제된 객체는 조회되지 않고, 에러가 뜸)"*

### 비밀번호와 세션 (LAB 2)
- 비밀번호는 그대로 저장하지 않고 `pwd_context.hash()`로 bcrypt 해시를 저장, 로그인 때 `pwd_context.verify()`로 비교합니다.
- 로그인에 성공하면 `request.session["username"]`에 저장하고, 로그아웃은 `session.pop("username", None)`. `/me`는 세션에 값이 없으면 401입니다.

### 사용자별 데이터 (LAB 3)
- `Memo`에 `user_id = Column(Integer, ForeignKey("users.id"), nullable=False)`와 `relationship("User")`를 추가했습니다.
- `get_current_user`를 의존성으로 만들어, 세션 → `User` 조회까지 한 곳에서 처리합니다. 세션이 없으면 401, 사용자가 없으면 404입니다.
- 조회·수정·삭제 모두 `filter(Memo.id == memo_id, Memo.user_id == user.id)`로 **내 메모만** 찾게 했습니다. 다른 사용자가 내 메모를 지우려 하면 404가 나는 것을 확인했습니다.
- 템플릿에서는 `{% for memo in memos %} … {% else %} memo가 없습니다. {% endfor %}`로 빈 목록을 처리했습니다.

### 화면에서 API 호출하기 (LAB 4)
- `fetch(url, { method, headers: {'Content-Type': 'application/json'}, body: JSON.stringify(...) })`로 서버에 요청하고 `response.ok`로 성공 여부를 나눴습니다.
- 각 줄에 내 주석을 달았습니다: *"GET이면 생략 가능"*, *"body가 JSON이라고 알림"*, *"JS 객체 → JSON 문자열"*

### 예외 처리 (LAB 5)
- 가입 전에 같은 `username`이 있는지 먼저 조회해 **400**을 돌려줍니다.
- `db.commit()`을 `try/except`로 감싸 실패하면 `db.rollback()` 후 **500**을 냅니다.
- 비로그인 상태로 `/memos/`에 오면 에러 대신 `RedirectResponse(url="/", status_code=303)`로 홈으로 보냅니다.
- 화면에서는 `response.json().then(body => ({status, body}))`로 상태 코드와 본문을 함께 받아, 200이 아니면 `body.detail`을 그대로 alert합니다.

## 2. 막혔던 곳과 실수

12/13에 SQLite로 다시 실행해 확인한 것(✅)과, 코드를 읽고 찾은 것(📖)을 나눴습니다.

| LAB | 증상 | 원인 | 고치는 법 / 이후 |
|---|---|---|---|
| 2~4 | ✅ 같은 아이디로 다시 가입하면 `IntegrityError: UNIQUE constraint failed: users.username`로 서버 에러 | `username`에 `unique=True`는 걸었지만, 가입 전에 중복을 확인하지 않음 | **LAB 5에서 해결**: 먼저 조회해 400 반환. 재실행 결과 `400 이미 동일 사용자 이름이 가입되어 있습니다.` |
| 4 | ✅ 삭제 버튼을 누르면 `ReferenceError: title is not defined`, fetch가 호출되지 않음 | `deleteMemo` 안에 없는 변수 `title`, `content`로 body를 만듦. DELETE에는 body가 필요 없음 | body를 지우고 `fetch('/memos/' + id, { method: 'DELETE' })` 후 새로고침 |
| 4 | ✅ 로그아웃 버튼을 누르면 `ReferenceError: username is not defined` | `logout` 안에서 정의하지 않은 `username`을 body에 넣음. 서버는 세션으로 사용자를 알기 때문에 body가 필요 없음 | body를 지움 |
| 4 | 📖 삭제에 성공해도 화면이 그대로 | 과제 지시는 "성공하면 새로고침"인데 alert만 띄움 | `window.location.reload()` 추가 |
| 4 | 📖 `list_memos`에 쓰이지 않는 `username = db.query(User)...all()` 한 줄 | 처음엔 DB에서 이름을 찾으려다 `user.username`으로 바꾸고 남김 | 삭제. 쿼리가 한 번 더 나가기만 함 |
| 2 | 📖 로그인 성공 시 `db.commit()` | 조회만 하는데 커밋을 부름 | 삭제 (세션 저장은 DB와 무관) |
| 3 | 📖 404에 `detail`이 없어 `{"detail":"Not Found"}`만 나감 | `HTTPException(status_code=404)`만 씀 | LAB 1처럼 사용자에게 보일 메시지를 넣음 |
| 0 | 📖 문서 주석에 `{name} : 쿼리 파라미터` | 경로 매개변수와 쿼리 매개변수를 섞어 적음 | `{name}`은 **경로** 매개변수 |
| 0 | 📖 `# 도전과제 3` 제목만 있음 | 미작성 | — |
| 1 | 📖 `MemoOut`의 `ConfigDict` 주석이 "column 값을 json으로 바꿈" | `from_attributes=True`의 역할을 넓게 적음 | Pydantic이 `dict` 키 대신 **객체 속성**(`memo.id`)을 읽게 하는 옵션. JSON 변환은 FastAPI가 함 |

## 3. 다시 실행해 본 결과 (12/13, SQLite)

LAB 2~5는 기본 DB가 SQLite라 그대로, LAB 1은 `DATABASE_URL`을 SQLite로 바꿔 `TestClient`로 호출했습니다.

| LAB | 요청 | 결과 |
|---|---|---|
| 0 | `GET /hello/네트?age=20` / `?age=abc` | `200 {"greeting":"안녕하세요, 네트님!","age":20}` / `422` |
| 1 | 생성 → 목록 → `PUT /memos/1 {"title":"t2"}` | `content`는 그대로, `title`만 바뀜 |
| 1 | `PUT /memos/99`, 삭제 후 다시 삭제 | `404 메모를 찾을 수 없습니다.` / `404 해당 메모는 존재하지 않아 삭제할 수 없습니다.` |
| 2 | 로그인 → `/me` → 로그아웃 → `/me` | `200 {"username":"a"}` → `401 Not authorized` |
| 3 | 비로그인 `GET /memos/` | `401` |
| 3~5 | 사용자 b가 a의 메모 삭제 | `404` (내 메모만 보임) |
| 5 | 중복 가입 / 틀린 비밀번호 / 비로그인 `GET /memos/` | `400` / `401 로그인을 실패했습니다.` / `303` 리다이렉트 |

## 4. 다음에 할 것
- LAB 4의 삭제·로그아웃 `fetch`에서 body 제거 (LAB 5 템플릿은 body 없이 제공됨)
- LAB 0 도전과제 3, 주석 정정
- 비밀번호를 코드 기본값에 넣지 않고 환경변수(`DATABASE_URL`)로만 받는 습관 들이기
- 세션 패턴은 [week_sqlalchemy_orm](../week_sqlalchemy_orm/)에서 이어서 학습
