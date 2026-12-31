# JavaScript 콜백 · 클로저 · Promise

> 함수를 값으로 넘기는 콜백에서 시작해, 클로저와 Promise 체이닝까지 이어서 연습한 실습

## 문제 정의

화면은 사용자의 입력을 기다리고, 서버는 응답이 올 때까지 시간이 걸립니다. 언제 실행될지 모르는 코드를 **순서대로 연결하고, 필요한 값을 기억해 두는 방법**이 필요합니다.

## 해결

- **콜백**: `forEach`, `map`, `filter`를 `for` 문으로 직접 만들어 콜백이 언제 호출되는지 확인했습니다. 이어서 성적 처리, 매출 집계, 정산을 배열 메서드로 풀고, 중첩된 콜백을 Promise와 `async/await`로 바꿨습니다.
- **클로저**: 계좌 잔액을 함수 안에 숨기고 입금, 출금, 조회 함수로만 다루게 했습니다. 버튼마다 클릭 횟수를 따로 기억하는 카운터도 만들었습니다.
- **미니 쇼핑몰**: 검색, 카테고리, 정렬을 `filter`와 `sort`로 연결했습니다. 검색은 `debounce`로 입력이 멈춘 뒤 한 번만 실행합니다. 장바구니는 같은 상품을 수량으로 묶습니다.
- **Promise 체이닝**: 재고 확인 → 결제 → 배송 요청을 중첩 없이 `then`으로 이었습니다.

## 설계도

미니 쇼핑몰은 상태를 바꾼 뒤 화면을 다시 그리는 한 방향 흐름입니다.

```mermaid
flowchart LR
    IN["검색 입력"] -->|"debounce 300ms"| R["render()"]
    CH["카테고리 · 정렬 변경"] --> R
    R --> V["getVisibleProducts()<br/>filter → filter → sort"] --> L["상품 목록"]
    ADD["담기 · + · -"] --> C[("cart<br/>상품별 수량")] --> RC["renderCart()"] --> T["개수 · 합계"]
```

## 실행 결과

| 실습 | 확인한 내용 |
|---|---|
| `callback/07_chaining_order_report.html` | 결제 완료 6건, 결제 249,000원 − 수수료 8,217원 = 정산 240,783원 |
| `callback/09_async_callback.html` | 콜백 중첩과 `async/await`가 같은 순서(재고 → 결제 → 배송)로 출력 |
| `closure/bankAccount.js` | 100,000원에서 50,000원 입금, 10,000원 출금 후 잔액 `140000`. `account.balance`로 직접 읽으면 `undefined` |
| `mini_shop/` | "키보드" 검색 시 2개, 평균 67,000원 |
| `promise/04_practice_order_chaining.mjs` | 재고 → 결제 → 배송 순서로 출력된 뒤 `체인 끝` |

### 고친 버그

"평점 높은 순"을 골라도 가격이 낮은 순으로 나왔습니다. `b.rating`을 `b.raing`으로 잘못 써서 뺄셈 결과가 `NaN`이 됐고, `||` 뒤의 가격 비교가 대신 실행된 것이 원인입니다. 오류 메시지가 없어서 화면의 순서를 직접 비교해야 알 수 있었습니다.

콜백 실습에서도 세 곳을 고쳤습니다.

| 파일 | 증상 | 원인 |
|---|---|---|
| `callback/05` | 커피 매출이 32,500원이 아니라 13,500원으로 나옴 | `acc[key] \|\| 0 + 금액`은 `+`를 먼저 계산해, 두 번째 주문부터 더해지지 않음. `(acc[key] \|\| 0) + 금액`으로 수정 |
| `callback/01` | 중간에 `TypeError`로 멈춤 | 함수 `sayHello` 대신 실행 결과 `sayHello()`를 넘김 |
| `callback/04` | 마지막 줄에서 `TypeError` | 괄호 위치가 잘못돼 `console.log()`의 결과에 `.filter()`를 호출함 |

## 파일 구성

| 폴더 | 내용 |
|---|---|
| [`callback/`](callback) | 콜백 기초, 배열 메서드 직접 만들기, `reduce` 집계, 이벤트, 비동기 콜백 |
| [`closure/`](closure) | 클로저 기초, 계좌 잔액 숨기기, 버튼별 클릭 카운터 |
| [`mini_shop/`](mini_shop) | 검색 · 필터 · 정렬 · 장바구니 |
| [`promise/`](promise) | Promise 만들기, `then` 체이닝, 주문 처리 연습 |

문제 설명과 제공 데이터, 화면 틀은 수업에서 받은 것이고, TODO 아래의 코드가 풀이입니다.

## 실행 방법

- `.html`은 브라우저로 엽니다.
- `.mjs`와 `bankAccount.js`는 Node.js로 실행합니다. 예: `node promise/03_promise_basics.mjs`
