import { useState } from 'react';

// practice 폴더의 실습을 파일 이름순으로 모두 불러온다
const practices = Object.entries(import.meta.glob('./practice/P*.jsx', { eager: true, import: 'default' }))
  .map(([path, Component]) => ({ name: path.slice('./practice/'.length, -'.jsx'.length), Component }));

function App() {
  const [name, setName] = useState(practices[0]?.name);
  const current = practices.find((p) => p.name === name);

  return (
    <main>
      <nav>
        {practices.map((p) => (
          <button key={p.name} type="button" disabled={p.name === name} onClick={() => setName(p.name)}>{p.name}</button>
        ))}
      </nav>
      {current && <current.Component key={name} />}
    </main>
  );
}

export default App;
