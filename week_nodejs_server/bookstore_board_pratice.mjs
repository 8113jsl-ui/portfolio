/*
 =====================================================================
  [서버 08 실습] 한줄책방 손님 게시판 만들기                    [학생용]
 =====================================================================
  📖 시나리오
    동네 서점 "한줄책방"은 손님 후기를 종이 방명록에 받아 왔습니다.
    방명록이 자꾸 없어지자 사장님이 여러분에게 부탁했습니다.

      "손님이 브라우저에서 글을 남기고, 전체 글도 볼 수 있게 해 주세요.
       잘못 올라온 글은 제가 번호로 지울 수 있으면 좋겠어요."

    화면의 등록 폼은 이미 만들어져 있습니다. 여러분은 서버 기능과
    글 목록을 화면에 보여주는 코드를 완성합니다.

  🎯 학습 목표
    · GET · POST · DELETE 요청을 처리하는 API 를 만든다
    · 결과를 상태 코드 200 · 201 · 204 · 404 로 알린다
    · fetch 로 받은 목록을 브라우저 화면에 보여준다

  📌 API 스펙
     GET    /            손님 화면 (등록 폼 + 글 목록)
     GET    /posts       전체 글 목록 (배열)
     POST   /posts       글 등록 — 본문 { title, name, text }
     DELETE /posts/:id   글 삭제

  ▶ 준비 : npm install express
  ▶ 실행 : node 08_bookstore_board_student.mjs
           코드를 고치면 Ctrl + C 로 끄고 다시 실행합니다.
           (글은 메모리에만 저장되므로 서버를 끄면 사라집니다)
 =====================================================================
*/
import express from 'express';

const app = express();
const PORT = process.env.PORT ?? 3000;

// ---------------------------------------------------------------------
// TODO 1 : 준비하기
//   · JSON 본문과 HTML 폼 본문을 읽는 미들웨어를 각각 등록한다
//   · 글을 담을 빈 배열 posts 와, 다음 글 번호 nextId (1부터) 를 만든다
//   💡 두 변수 모두 나중에 값이 바뀝니다. const 와 let 중 무엇을 써야 할까요?
// ✏️ 여기에 작성
app.use(express.json());
app.use(express.urlencoded( { extended: false }));

let posts = [];
let nextId = 1;

// ---------------------------------------------------------------------
// TODO 2 : 전체 글 목록  GET /posts
//   · posts 배열을 JSON 으로 응답한다
//   ✅ 확인 : 주소창에 http://localhost:3000/posts → []
// ✏️ 여기에 작성
app.get('/posts', (req, res) => res.json(posts));


// ---------------------------------------------------------------------
// TODO 3 : 글 등록  POST /posts
//   · req.body 에서 title, name, text 를 꺼낸다
//   · id 와 createdAt(현재 시각, ISO 문자열) 을 붙여 posts 에 추가한다
//   · 상태 코드 201 과 등록된 글을 응답한다
//   ✅ 확인 : http://localhost:3000/ 에서 글을 등록 → 등록된 글이 JSON 으로 보임
// ✏️ 여기에 작성
app.post('/posts', (req, res) => {
    const { title, name, text } = req.body;
    const postData = { id: nextId++, title, name, text, createdAt: new Date().toISOString() };
    posts.push(postData);
    res.status(201).json(postData);
});


// ---------------------------------------------------------------------
// TODO 4 : 글 삭제  DELETE /posts/:id
//   · 주소의 id 를 숫자로 바꾼다
//   · 그 id 의 글만 빼고 나머지를 남긴다
//   · 지워진 글이 없으면 404 와 { error: '게시글이 없습니다' }
//   · 지웠으면 204 (본문 없음)
//   💡 삭제 전과 후의 글 개수를 비교해 보세요.
// ✏️ 여기에 작성
app.delete('/posts/:id', (req, res) => {
    const id = Number(req.params.id);
    const before = posts.length;
    posts = posts.filter(post => post.id !== id);
    if (posts.length === before) return res.status(404).json({ error: '게시글이 없습니다' });
    res.status(204).end();
})


// ---------------------------------------------------------------------
// 손님 화면 — 등록 폼은 완성되어 있습니다. <script> 안의 TODO 5 만 작성하세요.
app.get('/', (req, res) => {
  res.send(`
    <!DOCTYPE html>
    <html lang="ko">
    <head><meta charset="utf-8"><title>한줄책방</title></head>
    <body>
      <h1>한줄책방 손님 게시판</h1>
      <form action="/posts" method="post">
        <p><input name="title" placeholder="제목"></p>
        <p><input name="name" placeholder="이름"></p>
        <p><textarea name="text" placeholder="내용"></textarea></p>
        <button>등록</button>
      </form>

      <h2>전체 글 목록</h2>
      <ul id="list"></ul>

      <script>
        async function showPosts() {
          // TODO 5 : 글 목록을 화면에 보여주기
          //   · fetch 로 /posts 를 요청하고, 응답을 배열로 바꾼다
          //   · 글마다 li 를 만들어 "번호. 제목 / 이름 / 내용" 을 넣고 #list 에 추가한다
          //   💡 글자는 innerHTML 말고 textContent 로 넣으세요.
          //   ⚠️ 이 부분은 서버의 백틱 문자열 안이므로, 백틱 대신 따옴표와 + 를 쓰세요.
          // ✏️ 여기에 작성
          const res = await fetch('/posts');
          const posts = await res.json();
          const list = document.querySelector('#list');
          
          for (const post of posts) {
            const li = document.createElement('li');
            li.textContent = post.id + '. ' + post.title + ' / ' + post.name + ' / ' + post.text;

            const button = document.createElement('button');
            button.textContent = '삭제';
            button.addEventListener('click', async () => {
              const deleteRes = await fetch('/posts/' + post.id, { method: 'DELETE' });
              if (deleteRes.status === 204) {
                  li.remove();
              } else {
                alert('삭제하지 못했습니다');
              }
            });
            li.append(button);
            list.append(li);
          }
        };
        showPosts();
      </script>
    </body>
    </html>
  `);
});

app.listen(PORT, () => console.log('한줄책방 서버 시작 : http://localhost:' + PORT));

/*
 =====================================================================
  ✅ 완성 확인 — 서버를 다시 켜고 순서대로 해 보세요
 =====================================================================
  콘솔 코드는 http://localhost:3000/ 화면에서 F12 → Console 에 입력합니다.

  [v] 1. 주소창에 /posts 입력                       → []
  [v] 2. 콘솔에서 JSON 으로 등록                    → 201
         (await fetch('/posts', {
           method: 'POST',
           headers: { 'Content-Type': 'application/json' },
           body: JSON.stringify({ title: '첫 방문', name: 'andy', text: '조용해서 좋아요' })
         })).status
  [v] 3. 화면의 폼으로 글 등록 (제목: 추천해요)      → id 가 2 인 글
  [v] 4. http://localhost:3000/ 을 다시 열기         → 목록에 글 두 개
  [ ] 5. 콘솔에서 1번 글 삭제                        → 204
         (await fetch('/posts/1', { method: 'DELETE' })).status
  [v] 6. 5번을 한 번 더 실행                         → 404
  [v] 7. 폼으로 글을 하나 더 등록                    → id 가 3 (1 을 다시 쓰지 않음)
  [v] 8. http://localhost:3000/ 을 다시 열기         → 2번, 3번 글만 보임

 =====================================================================
  🚀 도전 과제 (먼저 끝났다면)
 =====================================================================
  사장님 : "콘솔은 어려워요. 글 옆에 삭제 버튼을 달아 주세요!"
   · li 마다 [삭제] 버튼을 추가한다
   · 누르면 DELETE /posts/번호 를 요청하고, 204 이면 그 글을 화면에서 없앤다

 =====================================================================
  🤔 생각해 보기
 =====================================================================
  1) 새 글 번호를 posts.length + 1 로 만들면 어떤 문제가 생길까?
  ✏️

  2) 제목 없이 {} 를 POST 하면 어떻게 저장될까? 어떻게 막아야 할까?
  ✏️

  3) 삭제에 실패해도 항상 200 을 보내면 클라이언트는 무엇이 불편할까?
  ✏️

*/
