# 스터디 노트: FastAPI + MySQL (회원 관리 v1·v2, 상품 재고 관리)

PyMySQL로 SQL을 직접 작성하는 FastAPI 앱을 만들었습니다. 회원 관리(v1 한 파일 → v2 계층 분리)를 먼저 하고, 같은 패턴을 **상품 재고 관리** 과제에 적용했습니다.

> 회원 관리 v1·v2의 구조 비교, 핵심 개념(bcrypt, `%s` 바인딩, 커밋, `Depends(get_db)`, PRG), 트러블슈팅 21건, API 테스트 22건은
> 최종본을 정리한 [fastapi_basic/step_user_mysql/study](../fastapi_basic/step_user_mysql/study/README.md)에 있습니다.
> 이 노트는 그 내용을 반복하지 않고, **이 폴더에만 있는 것**(상품 재고 관리 과제, 회원 관리 사본과 최종본의 차이)을 정리합니다.

| 순서 | 파일 | 한 일 |
|---|---|---|
| 1 | [user_v1_v2/v1/main.py](user_v1_v2/v1/main.py) | 회원 관리 v1 (한 파일, STEP 1~8). 최종본과 다른 곳 3줄 → 아래 2절 |
| 2 | [user_v1_v2/v2/](user_v1_v2/v2/) | 회원 관리 v2 (config / database / schemas / security / crud / services / routers) |
| 3 | [product_homework/main.py](product_homework/main.py) | 상품 재고 관리 v1: 등록·검색·상세·가격 수정·입고·출고·삭제 (JSON API 7개 + HTML 화면 8개) |

## 1. 배운 개념 (상품 재고 관리에서 새로 나온 것)

회원 관리와 같은 패턴(`DB_CONFIG` → `init_db` → Pydantic → DB 함수 → 업무 로직 → API → HTML)에 아래 개념이 더해졌습니다.

### 업무 규칙을 상태 코드로
| 규칙 | 어디서 막나 | 코드 |
|---|---|---|
| 상품 코드 `AB-1234` 형식 (`^[A-Z]{2}-\d{4}$`) | `ProductCreate`의 `Field(pattern=...)` | 422 |
| 가격 0~10,000,000 / 재고 0~100,000 / 수량 1~10,000 | `Field(ge=..., le=...)` | 422 |
| 상품 코드 중복 | DB `UNIQUE` → `IntegrityError` → `create_product` | 409 |
| 없는 상품 | `get_product_or_404` | 404 |
| 현재와 같은 가격 | `change_price` | 400 |
| 재고보다 많이 출고 | `stock_out` (`rowcount == 0`) | 400 |
| 재고가 남은 상품 삭제 | `delete_product` | 400 |

### 재고 계산은 SQL 안에서
```python
cur.execute("UPDATE product SET stock = stock - %s WHERE id = %s AND stock >= %s",
            (quantity, product_id, quantity))
count = cur.rowcount   # 조건을 만족하지 못하면 0
```
- 파이썬에서 재고를 읽어 빼고 다시 저장하지 않고, **조건부 UPDATE 한 문장**으로 "재고가 충분할 때만" 뺍니다.
- `cur.rowcount`는 실제로 바뀐 행 수입니다. 0이면 재고 부족으로 보고 400을 냅니다.

### LIKE 검색과 `%` 위치
- `like = f"%{keyword}%"`를 만들어 `%s`로 넘깁니다. `%`를 SQL 문자열에 직접 넣지 않습니다. 검색어가 빈 문자열이면 `%%`가 되어 전체 조회가 됩니다.
- `name LIKE %s OR code LIKE %s`라서 값 튜플에 `(like, like)` 두 번 넣었습니다.

### Jinja2 사용자 정의 필터
- `format_won(1500)` → `"1,500원"` (`f"{value:,}원"`), `stock_status` → 품절(0 이하) / 부족(10 미만) / 정상
- `templates.env.filters["won"] = format_won`으로 등록하면 템플릿에서 `{{ p.price|won }}`으로 씁니다.

### 폼 값은 문자열
- `price: str = Form(...)`로 받고 `PriceUpdate(price=price)`를 만들면 Pydantic이 `"1500"` → `1500`으로 바꾸고, `"abc"`면 `ValidationError`를 냅니다.

### 경로 선언 순서
- `GET /products/new`를 `GET /products/{product_id}`보다 **먼저** 선언했습니다. 순서가 바뀌면 `"new"`를 `int`로 바꾸려다 422가 납니다.

### 내 주석에 남긴 것
- `**DB_CONFIG`: 딕셔너리를 `host="127.0.0.1", port=3306, ...` 키워드 인자로 풀어 넘김 (v1에는 "딕셔너리 언패킹"으로 적음)
- `Field(...)`의 `...`: "엘립시스 (필수값 : 파이썬 내장상수)"
- 회원 v1: "STEP 1 → STEP 6으로 갈수록 점점 사용자에게 가까워진다", 업무 로직을 "MVC 중 Controller 파트"로 표시

## 2. 막혔던 곳과 실수

### 회원 관리 사본(`user_v1_v2`)에 남아 있는 오류
이 폴더의 회원 관리 코드는 최종본(`fastapi_basic/step_user_mysql`)과 비교하면 아래가 다릅니다. 최종본에서는 모두 고쳐져 있습니다. 실행 기록은 없고 **코드 비교로 찾은 것**입니다.

| 파일 | 증상 (예상) | 원인 | 고치는 법 |
|---|---|---|---|
| v1 `render_detail` | 상세 화면에 회원 정보가 안 나옴 | 템플릿에 `{"user": user_id}`로 **숫자 id**를 넘김. 조회한 `user`(dict)를 넘겨야 함 | `{"user": user, ...}` |
| v1 `page_change_password` | 비밀번호가 틀리면(401) 화면 대신 `AttributeError` | `except HTTPException` 안에서 `validation_message(e)` 호출. 이 함수는 `ValidationError` 전용(`e.errors()`) | `error=e.detail` |
| v1 `page_withdraw` | 탈퇴 비밀번호가 틀리면 같은 `AttributeError` | 위와 같음 | `error=e.detail` |
| v2 `pages.py` | 현재 비밀번호를 8자 미만으로 내면 기본 문구("입력값을 확인하세요.")만 나옴 | `FIELD_ERRORS`에 `current_password` 키가 없음 | `"current_password": "비밀번호는 8~20자로 입력하세요."` 추가 |
| v1 `api_get_user` | 상세 조회 한 번에 SELECT가 2번 실행됨 | `db_get_user(user_id)`를 조건 검사와 반환에서 각각 호출 (연결도 2번 엶) | 변수에 한 번 받아 쓰기. v2에서는 `services.get_user_or_404`로 정리됨 |

> `HTTPException`에 `validation_message`를 쓴 실수는 최종본 트러블슈팅 [E. 예외 처리](../fastapi_basic/step_user_mysql/study/03_트러블슈팅.md#e-예외-처리)와 같은 종류입니다.
> 상품 재고 관리의 `page_change_price`, `page_stock_out`, `page_delete`에서는 `except HTTPException`에 `e.detail`을 썼습니다.

### 상품 재고 관리
업무 규칙 6개는 모두 구현되어 있었지만, 테스트를 붙이면서 아래 표의 검색·삭제 오류 2건을 찾아 고쳤습니다. HTML 화면은 `templates/`가 없어 테스트에 넣지 않았습니다.

| 파일 | 증상 | 원인 | 고치는 법 |
|---|---|---|---|
| `db_get_products` (수정함) | `%`나 `_`를 검색하면 모든 상품이 나옴 | `LIKE`에서 `%`와 `_`는 아무 글자나 뜻하는 와일드카드 | 검색어의 `%`, `_`, `\` 앞에 `\`를 붙임 |
| `delete_product` (수정함) | 재고 확인 직후 입고가 들어오면 재고가 있는 상품도 삭제됨 | 확인(`SELECT`)과 삭제(`DELETE`)가 따로 실행됨 | `DELETE`에 `AND stock <= 0` 조건을 넣고 `rowcount`로 판단 (출고와 같은 방식) |
| product_homework | `/docs` 예시 값이 `"sdfjlakfjslkj"` | `Field(examples=[...])`에 임의 문자열을 넣음 | `examples=["무선 키보드"]`처럼 의미 있는 값 |
| product_homework | 이 폴더만으로는 HTML 화면이 뜨지 않음 | `templates/`(index, new, detail)가 저장소에 없음 (강사 제공 파일) | 실행할 때 `templates/` 폴더를 함께 둠 |

## 3. 과제 답·실습 기록

### 상품 재고 관리 STEP별 작성 내용
| STEP | 작성한 것 |
|---|---|
| 1 | `DB_CONFIG` (비밀번호는 `os.getenv("DB_PASSWORD", ...)`), `get_connection()` |
| 2 | `product` 테이블 SQL (컬럼 7개, `code UNIQUE`, `stock DEFAULT 0`, `updated_at ON UPDATE`), `init_db()` |
| 3 | 필터 함수 2개 (`format_won`, `stock_status`) |
| 4 | 정규식 `CODE_PATTERN`, Pydantic 모델 4개 (`ProductCreate`, `ProductOut`, `PriceUpdate`, `StockChange`) |
| 5 | DB 함수 7개 (등록, 목록·검색, 상세, 가격 수정, 입고, 출고, 삭제) |
| 6 | 업무 로직 6개 (`create_product`, `get_product_or_404`, `change_price`, `stock_in`, `stock_out`, `delete_product`) |
| 7 | JSON API 7개 |
| 8 | HTML 화면 8개 (목록, 등록 폼, 등록 처리, 상세, 가격 수정, 입고, 출고, 삭제). 입고는 예시로 제공됨 |

### 회원 관리 사본과 최종본의 그 밖의 차이 (오류 아님)
| 항목 | 이 폴더 | 최종본 |
|---|---|---|
| v2 테이블 이름 | `user` | `user2` |
| v2 `render_detail` 시그니처 | `(request, conn, user_id, ...)`, 내부에서 `services.get_user_or_404` | `(request, user_id, ..., conn=Depends(get_db))`, 호출할 때 `conn=conn` |
| v1 DB 비밀번호 | `os.getenv("DB_PASSWORD", ...)` | 자리표시자 문자열 |

## 4. 다음에 할 것
- `user_v1_v2`의 오류 4건을 최종본처럼 고치거나, 최종본만 남기고 이 사본은 정리하기
- 상품 재고 관리를 Postman으로 테스트해 회원 관리처럼 [API 테스트 결과서](../fastapi_basic/step_user_mysql/v2/docs/api-test.md) 형식으로 기록하기 (중복 코드 409, 재고 부족 400, 재고 남은 상품 삭제 400, 경로 순서)
- 상품 재고 관리도 v2(config / crud / services / routers)로 나누기
- SQL 직접 작성 대신 ORM을 쓰는 방법은 [week_sqlalchemy_orm](../week_sqlalchemy_orm/)에서 이어서 학습
