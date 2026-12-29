# Node.js 서버와 Express

> 내장 `http` 모듈로 서버를 직접 만들어 본 뒤, 같은 기능을 Express로 옮기고 게시판 API까지 만든 실습

## 문제 정의

Express는 편리하지만 처음부터 쓰면 라우팅, 상태 코드, 오류 처리를 누가 해 주는지 알기 어렵습니다. 또 Node.js는 JavaScript를 스레드 하나로 실행하므로, 오래 걸리는 코드 하나가 다른 요청까지 멈출 수 있습니다.

## 해결

- **직접 만들기**: `http` 모듈로 응답, 경로 구분, 쿼리 스트링 처리를 만들었습니다.
- **라우터 맵**: 늘어나는 `if / else if`를 `경로 → 함수` 객체로 바꾸고 404, 405, 500 응답을 나눴습니다.
- **Express로 옮기기**: 같은 기능을 `app.get`과 미들웨어로 다시 만들었습니다.
- **게시판**: 글 목록, 등록, 삭제 API를 만들고 `fetch`로 화면에 연결했습니다.

## 설계도

```mermaid
flowchart LR
    B["브라우저"] -->|"GET / · POST · DELETE"| M["본문 파서<br/>json · urlencoded"]
    M --> R{"경로"}
    R -->|"GET /posts"| L["목록 200"]
    R -->|"POST /posts"| C["등록 201"]
    R -->|"DELETE /posts/:id"| X["삭제 204<br/>없으면 404"]
    L & C & X --> P[("posts 배열<br/>메모리 저장")]
```

## 정량 성과

`/wait`는 100ms를 비동기로 기다리고, `/block`은 100ms 동안 CPU를 붙잡습니다. k6로 가상 사용자 20명이 10초씩 반복 요청한 결과입니다.

| 경로 | 처리한 요청 | 평균 응답 시간 | 실패 |
|---|---|---|---|
| `/wait` (비동기) | 1,800건 | 110ms | 0건 |
| `/block` (동기) | 118건 | 1.86초 | 0건 |

걸리는 시간은 같은 100ms인데 처리량이 약 15배 차이 났습니다. `/block`은 앞 요청이 끝날 때까지 나머지가 줄을 서기 때문입니다.

## 고친 버그

한줄책방 화면에서 글 목록과 삭제 버튼이 나오지 않았습니다. `else {`를 닫는 중괄호가 빠져 브라우저가 `<script>` 전체를 실행하지 못한 것이 원인입니다. 화면 코드는 서버에서 문자열일 뿐이라 **서버는 오류 없이 켜지고, 브라우저 Console에만 오류가 나옵니다.**

## 파일 구성

| 파일 | 내용 |
|---|---|
| `01_ok_server.mjs` | 가장 작은 서버, `favicon.ico` 요청 처리 |
| `02_router.mjs` | 경로별 응답과 404 |
| `03_query_dynamic.mjs` | 쿼리 스트링, JSON 응답, 잘못된 값은 400 |
| `04_router_map.mjs` | 라우터 맵, 405와 500 |
| `05_blocking_benchmark.mjs`, `load_test.js` | 비동기와 동기 처리 비교, k6 부하 테스트 |
| `06_express_hello.mjs` | Express 라우팅과 오류 처리 미들웨어 |
| `08_board_basic.mjs` | 게시판 API와 등록 화면 |
| `bookstore_board_pratice.mjs` | 한줄책방 게시판, 화면에서 글 삭제 |

문제 설명과 제공 코드는 수업에서 받은 것이고, "여기에 작성" 아래가 풀이입니다.

## 한계

- 글을 메모리에만 저장해서 서버를 끄면 사라집니다.
- 게시판이 입력값을 검사하지 않아 제목 없는 글도 등록됩니다.

## 실행 방법

Node.js 22 이상이 필요합니다.

```bash
npm install
node bookstore_board_pratice.mjs   # http://localhost:3000
```

부하 테스트는 [k6](https://k6.io)를 설치한 뒤 터미널 두 개에서 실행합니다.

```bash
node 05_blocking_benchmark.mjs --serve
k6 run load_test.js
```
