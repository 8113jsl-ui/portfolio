/*
 =====================================================================
  [서버 01] OK 를 반환하는 서버 — http.createServer 의 기본 구조          ★☆☆☆☆
 =====================================================================
  ✏️ TODO 주석 아래 "✏️ 여기에 작성" 자리에 코드를 작성하고, 서버를 실행해 완성 기준과 비교하세요.
  🎯 학습 목표
    · node:http 모듈로 서버를 만들고 포트를 열어 요청을 기다리게 할 수 있다
    · 요청(req)마다 실행되는 콜백과 응답(res)의 상태 코드 · 헤더 · 본문 개념을 이해한다
  📌 요구사항
    ① import http from 'node:http'
    ② 포트는 환경변수 PORT 가 있으면 그 값, 없으면 3000
    ③ http.createServer((req, res) => { … }) — 모든 요청에 상태 200, Content-Type 'text/plain; charset=utf-8', 본문 'OK'
    ④ 요청이 올 때마다 콘솔에 '요청 : GET /경로' 출력
    ⑤ server.listen(PORT, 콜백) — 'OK 서버 시작 : http://localhost:3000' 출력
  ▶ 실행 : node 01_ok_server.mjs   → 브라우저 또는 Postman 으로 요청   (종료 : Ctrl + C)
  ✅ 완성 기준 (요청 → 응답)
     GET /            → 200 · OK
     GET /hello       → 200 · OK          (어떤 주소든 OK)
     응답 헤더 Content-Type : text/plain; charset=utf-8
 =====================================================================
*/

// TODO 1 : import http from 'node:http';
//          const PORT = process.env.PORT ?? 3000;
// ✏️ 여기에 작성

import http from 'node:http';

const PORT = process.env.PORT ?? 3000;


// TODO 2 : const server = http.createServer((req, res) => {
//              console.log('요청 : ' + req.method + ' ' + req.url);
//              res.statusCode = 200;
//              res.setHeader('Content-Type', 'text/plain; charset=utf-8');
//              res.end('OK');
//          });
// ✏️ 여기에 작성
const server = http.createServer((req, res) => {
    if (req.url === '/favicon.ico') {
      res.statusCode = 204;
      res.end();
      return;
    }
    console.log('요청 : ' + req.method + ' ' + req.url);
    res.statusCode = 200;
    res.setHeader('Content-Type', 'text/plain; charset=utf-8');
    res.end('OK');
    // res.write('OK');    -> 요청이 전달되지 않아, 계속 로딩 상태이다 (Timeout or 서버에서 연결을 끊을 때까지)
  }
);


// TODO 3 : server.listen(PORT, () => console.log('OK 서버 시작 : http://localhost:' + PORT));
// ✏️ 여기에 작성
server.listen(PORT, () => console.log('OK 서버 시작 : http://localhost:' + PORT));


// 🤔 생각해 보기
//   1) res.end() 를 빠뜨리면 브라우저에서 어떤 일이 생길까?
        // res.write('OK');  
        // ✏️ 1) 응답이 끝났다는 신호가 가지 않아 브라우저가 계속 로딩 상태로 기다린다.
        //     요청은 서버에 정상적으로 도착하지만(콘솔에 로그가 찍힘), 응답이 완료되지 않아 타임아웃되거나 연결이 끊길 때까지 대기한다.

//   2) 브라우저로 http://localhost:3000 을 한 번 열었는데 콘솔에 요청이 두 줄(GET / · GET /favicon.ico) 찍히는 이유는?
// ✏️ 1) 브라우저가 페이지(GET /)를 요청한 뒤, 탭에 표시할 아이콘을 얻으려고 GET /favicon.ico 를 자동으로 한 번 더 요청하기 때문이다.
// ✏️ 2) createServer 의 콜백은 요청마다 실행되므로 콘솔에 두 줄이 찍힌다. (Postman 은 favicon 을 요청하지 않아 한 줄만 찍힌다)
