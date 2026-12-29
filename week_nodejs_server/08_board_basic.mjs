/*
 =====================================================================
  [서버 08] 게시판 API 기본 — 목록 · 등록 · 삭제                           ★★★☆☆
 =====================================================================
  ✏️ TODO 주석 아래 "✏️ 여기에 작성" 자리에 코드를 작성하고, 서버를 실행해 완성 기준과 비교하세요.
  🎯 학습 목표
    · Express 로 JSON 을 주고받는 API 서버를 만든다 (메모리 배열에 저장)
    · JSON 본문과 HTML 폼(x-www-form-urlencoded) 본문을 모두 받을 수 있게 미들웨어를 설정한다
    · 등록은 201 Created, 삭제 성공은 204 No Content, 없는 글은 404 처럼 상태 코드로 결과를 알린다
  📌 API 스펙
     GET    /posts       게시글 목록 (배열)
     POST   /posts       게시글 등록 — 본문 { title, name, text } → id · createdAt 을 붙여 저장
     DELETE /posts/:id   게시글 삭제
  📌 요구사항
    ① app.use(express.json()) · app.use(express.urlencoded({ extended: false }))
    ② let posts = [];  let nextId = 1;   ← id 는 삭제가 있어도 겹치지 않게 nextId 로 증가 (posts.length + 1 은 중복 위험)
    ③ GET /posts → res.json(posts)
    ④ POST /posts → { id: nextId++, title, name, text, createdAt: new Date().toISOString() } 추가 → 201 + 등록된 글
    ⑤ DELETE /posts/:id → 지웠으면 204(본문 없음), 없던 id 면 404 {"error":"게시글이 없습니다"}
  ▶ 실행 : node 08_board_basic.mjs   → Postman 또는 curl 로 요청
  ✅ 완성 기준 (요청 → 응답 · 순서대로)
     GET    /posts                                 → 200 · []
     POST   /posts  JSON {"title":"제목1","name":"andy","text":"안녕하세요"}  → 201 · {"id":1,"title":"제목1",…,"createdAt":"…"}
     POST   /posts  폼   title=제목2&name=bora&text=반가워요                → 201 · {"id":2,…}
     DELETE /posts/1                               → 204 · (본문 없음)
     DELETE /posts/1                               → 404 · {"error":"게시글이 없습니다"}
     POST   /posts  JSON {"title":"제목3","name":"chul","text":"세 번째"}    → 201 · {"id":3,…}    ← 1 이 다시 쓰이지 않음
     GET    /posts                                 → 200 · id 2 · 3 두 개
 =====================================================================
*/
import express from 'express';

const app = express();
const PORT = process.env.PORT ?? 3000;

// TODO 1 : app.use(express.json());
//          app.use(express.urlencoded({ extended: false }));
//          let posts = [];
//          let nextId = 1;
// ✏️ 여기에 작성
app.use(express.json());  
app.use(express.urlencoded( {extended: false } ));
// 파서를 먼저 정의한다 
// 분석하기 위하서는 파서가 반드시 필요하다
let posts = [];
let nextId = 1;




// TODO 2 : app.get('/posts', (req, res) => res.json(posts));
// ✏️ 여기에 작성
app.get('/posts', (req, res) => res.json(posts));

// TODO 3 : app.post('/posts', (req, res) => {
//              const { title, name, text } = req.body;
//              const post = { id: nextId++, title, name, text, createdAt: new Date().toISOString() };
//              posts.push(post);
//              res.status(201).json(post);
//          });
// ✏️ 여기에 작성
app.post('/posts', (req, res) => {
    const { title, name, text } = req.body;
    const post = { id: nextId++, title, name, text, createdAt: new Date().toISOString() };    // toISOString : ISO 날짜 형식의 문자열로 바꾸기
    posts.push(post);
    res.status(201).json(post);
});



// TODO 4 : app.delete('/posts/:id', (req, res) => {
//              const id = Number(req.params.id);
//              const before = posts.length;
//              posts = posts.filter(post => post.id !== id);
//              if (posts.length === before) return res.status(404).json({ error: '게시글이 없습니다' });
//              res.status(204).end();
//          });
// ✏️ 여기에 작성
app.delete('/posts/:id', (req, res) => {
    const id = Number(req.params.id);
    const before = posts.length;
    posts = posts.filter(post => post.id !== id);
    if (posts.length === before) return res.status(404).json({ error: '게시글이 없습니다' });
    res.status(204).end();    // 요청 성공했지만, 리턴할 데이터 없음
});


// 루트 추가
app.get('/', (req, res) => {
  res.send(`
    <h1>글 등록</h1>
    <form action="/posts" method="post">
      <p><input name="title" placeholder="제목"></p>
      <p><input name="name" placeholder="이름"></p>
      <p><textarea name="text" placeholder="내용"></textarea></p>
      <button>등록</button>
    </form>

    <h1>전체 글 목록</h1>
    <ul id="list"></ul>

    <script>
      async function showPosts() {
        const res = await fetch('/posts');      // 서버에 목록 요청
        const posts = await res.json();         // JSON을 배열로 변환
        const list = document.querySelector('#list');

        for (const post of posts) {             // 글을 하나씩 꺼내서
          const li = document.createElement('li');
          li.textContent = post.id + '. ' + post.title + ' / ' + post.name + ' / ' + post.text;
          list.append(li);                      // 화면에 추가
        }
      }
      showPosts();
    </script>
  `);
});


app.listen(PORT, () => console.log('게시판 서버 시작 : http://localhost:' + PORT));

// 🤔 생각해 보기
//   1) 제목 없이 {} 를 POST 하면 지금 코드는 어떻게 저장할까? 어떻게 막아야 할까? (→ 서버 09)
//   2) 삭제 결과를 res.json('OK') · res.json('NOT CHANGED') 처럼 항상 200 으로 보내면 클라이언트는 무엇이 불편할까?
// ✏️ 1) 
// ✏️ 2) 
