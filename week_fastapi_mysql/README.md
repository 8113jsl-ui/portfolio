# FastAPI + MySQL 회원·상품 관리

> PyMySQL로 SQL을 직접 작성하는 FastAPI 앱. 회원 관리(v1 한 파일 → v2 계층 분리)와 상품 재고 관리 과제

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.
회원 관리 v1·v2의 구조 비교, 트러블슈팅, API 테스트 결과는 최종본 [fastapi_basic/step_user_mysql](../fastapi_basic/step_user_mysql/study/README.md)에 정리되어 있습니다.

## 문제 정의

메모리에 저장하던 API를 실제 DB(MySQL)에 연결하면서, **입력 형식 검증**과 **업무 규칙**(중복 코드, 재고 부족, 재고가 남은 상품 삭제 금지 등)을 함께 지켜야 했습니다.
같은 규칙을 JSON API와 HTML 화면이 둘 다 써야 해서, 규칙을 한곳에 두는 구조가 필요했습니다.

## 해결

- 코드를 **DB 함수(SQL) → 업무 로직 → JSON API / HTML 화면** 순서로 층을 나눠, API와 화면이 같은 업무 로직 함수를 호출하게 했습니다.
- 형식 검증은 Pydantic `Field`(정규식, 범위)로 422, 업무 규칙은 업무 로직에서 `HTTPException`(404·409·400)으로 처리했습니다.
- 상품 코드 중복은 DB의 `UNIQUE` 제약에서 나는 `IntegrityError`를 잡아 409로 바꿨습니다.
- 출고는 `UPDATE ... SET stock = stock - %s WHERE id = %s AND stock >= %s` **한 문장**으로 처리하고, `cur.rowcount`가 0이면 재고 부족(400)으로 판단했습니다.
- 삭제도 `DELETE ... WHERE id = %s AND stock <= 0` 한 문장으로 처리해, 재고를 확인한 직후 입고가 들어와도 재고가 남은 상품은 지워지지 않습니다.
- 모든 SQL 값은 `%s` 자리표시자로 넘겼고, DB 비밀번호는 환경변수 `DB_PASSWORD`로 읽습니다.
- HTML 폼 처리 뒤에는 `RedirectResponse(..., status_code=303)`로 이동(PRG)하고, 가격·재고 표시는 Jinja2 사용자 정의 필터(`won`, `stock_status`)로 했습니다.

## 설계도

### 상품 재고 관리: 요청 처리 흐름

```mermaid
flowchart TD
    P[Postman] -->|/api/products ...| API[JSON API 7개]
    B[브라우저 폼] -->|/, /products/...| HTML[HTML 화면 8개]
    API --> V{Pydantic 검증}
    HTML --> V
    V -->|형식 오류| E422[422 / 폼에 오류 표시 400]
    V -->|통과| S[업무 로직<br/>create_product · change_price<br/>stock_in · stock_out · delete_product]
    S -->|404 · 409 · 400| EX[HTTPException]
    S --> D[DB 함수 7개<br/>SQL 직접 작성]
    D --> M[(MySQL product)]
    HTML -->|성공| R[303 Redirect - PRG]
```

### 테이블

```mermaid
erDiagram
    product {
        int id PK "AUTO_INCREMENT"
        varchar_7 code UK "KB-0001 형식"
        varchar_100 name
        int price "0 ~ 10,000,000"
        int stock "DEFAULT 0"
        datetime created_at
        datetime updated_at "ON UPDATE"
    }
    user {
        int id PK "AUTO_INCREMENT"
        varchar_50 name
        varchar_13 phone UK
        varchar_255 password "bcrypt 해시"
        datetime created_at
        datetime updated_at
    }
```

### 상품 재고 관리 API

| 기능 | 메서드 | 주소 | 요청 바디 | 성공 | 실패 |
|---|---|---|---|---|---|
| 등록 | POST | `/api/products` | `ProductCreate` | 201 | 422, 409 (코드 중복) |
| 목록·검색 | GET | `/api/products?q=` | - | 200 | - |
| 상세 | GET | `/api/products/{product_id}` | - | 200 | 404 |
| 가격 수정 | PUT | `/api/products/{product_id}/price` | `PriceUpdate` | 200 | 404, 400 (같은 가격), 422 |
| 입고 | POST | `/api/products/{product_id}/stock-in` | `StockChange` | 200 | 404, 422 |
| 출고 | POST | `/api/products/{product_id}/stock-out` | `StockChange` | 200 | 404, 400 (재고 부족), 422 |
| 삭제 | DELETE | `/api/products/{product_id}` | - | 200 | 404, 400 (재고 남음) |

회원 관리 API 5개는 [최종본 README](../fastapi_basic/step_user_mysql/v2/README.md)를 참고하세요.

## 정량 성과

| 항목 | 결과 |
|---|---|
| 상품 재고 관리 | JSON API 7개 + HTML 화면 8개, DB 함수 7개, 업무 로직 6개, Pydantic 모델 4개, Jinja2 필터 2개 |
| 구현한 업무 규칙 | 6개 (코드 형식·중복, 값 범위, 재고 부족 출고, 재고 남은 상품 삭제, 같은 가격, 없는 상품) |
| 회원 관리 | v1 한 파일 (API 5개 + 화면 6개) → v2 11개 `.py` 파일로 분리 |
| 사본에서 찾은 오류 | 4건 + 비효율 1건 (최종본에서는 수정됨) → [STUDY.md](STUDY.md#2-막혔던-곳과-실수) |
| 상품 재고 관리 API 테스트 | 15개 통과 (수정 전 코드에서는 4개 실패: 특수문자 검색 3개, 삭제 1개) |

## 기술 스택

Python, FastAPI, MySQL, PyMySQL, Pydantic, bcrypt, Jinja2

## 파일 구성

| 파일 | 내용 |
|---|---|
| `product_homework/main.py` | 상품 재고 관리 v1 (한 파일, STEP 1~8) |
| `product_homework/test_product_api.py` | 상품 API 테스트 (테스트 전용 DB 사용) |
| `user_v1_v2/v1/main.py` | 회원 관리 v1 (단일 파일) |
| `user_v1_v2/v2/main.py`, `app/` | 회원 관리 v2 (config · database · schemas · security · crud · services · routers) |
| `STUDY.md` | 학습 노트: 새로 배운 개념, 사본의 오류, STEP별 작성 기록 |

HTML 템플릿(`templates/`)은 강사 제공 파일이라 포함하지 않았습니다.

## 실행 방법

MySQL 서버가 실행 중이어야 합니다. 서버가 시작될 때 `init_db()`가 DB와 테이블을 만듭니다.

```powershell
pip install fastapi uvicorn pymysql bcrypt jinja2 python-multipart

$env:DB_PASSWORD = "YOUR_PASSWORD"

# 상품 재고 관리
cd product_homework
uvicorn main:app --reload

# 상품 재고 관리 테스트 (product_homework 폴더에서)
pip install pytest httpx
pytest -q

# 회원 관리 v2
cd user_v1_v2/v2
uvicorn main:app --reload
```

- API: `http://127.0.0.1:8000/docs` 또는 Postman
- HTML 화면: `http://127.0.0.1:8000/` (`templates/` 폴더 필요)
