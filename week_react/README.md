# React 기초

> JSX부터 불변성까지, 작은 화면 8개를 만들며 React가 화면을 바꾸는 방식을 연습한 실습

## 문제 정의

DOM을 직접 다룰 때는 값이 바뀔 때마다 요소를 찾아 고쳐야 했습니다. 화면이 커질수록 어디를 고쳐야 하는지 놓치기 쉽습니다. React에서는 **state만 바꾸면 화면이 따라오게** 만들 수 있습니다.

## 해결

- **컴포넌트와 props**: 화면을 작은 함수로 나누고, 상품 목록은 `map`과 `key`로 반복해 그렸습니다.
- **이벤트**: 부모가 준 함수를 자식이 호출해, 클릭한 값을 부모에게 전달했습니다.
- **state**: 카운터, 화면 전환, 폼 메시지를 `useState`로 관리했습니다.
- **불변성**: 목록을 추가, 수정, 삭제할 때 원본 대신 새 배열을 만들었습니다.

## 설계도

할 일 목록(`P8_Immutable`)의 흐름입니다. 원본을 고치지 않고 새 배열을 넘겨야 React가 변경을 알아차립니다.

```mermaid
flowchart LR
    U["클릭"] --> A["추가<br/>[...todos, 새 항목]"]
    U --> T["완료 전환<br/>map + {...todo}"]
    U --> D["삭제<br/>filter"]
    A & T & D --> S["setTodos(새 배열)"] --> R["다시 렌더링"]
```

## 실행 결과

Vitest와 Testing Library로 쓴 테스트 10개가 모두 통과합니다.

### 고친 버그

할 일을 눌러도 취소선이 생기지 않고 `ReferenceError: t is not defined`가 났습니다. `map`의 매개변수는 `todo`인데 조건에는 `t.id`라고 쓴 것이 원인입니다. 추가와 삭제는 잘 되고 **항목을 눌렀을 때만** 오류가 나서, 화면을 여는 것만으로는 알 수 없었습니다.

### 개선한 점

폼 입력칸을 `e.target.title`로 읽으면 브라우저에서는 동작하지만, 테스트 환경(jsdom)에서는 모든 요소가 가진 `title` 속성이 대신 읽혔습니다. 이름이 겹치지 않는 `e.target.elements.title`로 바꿨습니다.

## 파일 구성

| 파일 (`src/practice/`) | 내용 |
|---|---|
| `P1_Jsx.jsx` | 변수 출력, `className`, `style` |
| `P2_Component.jsx` | 컴포넌트 나누기와 재사용 |
| `P3_Props.jsx` | props 전달, `map`과 `key` |
| `P4_Event.jsx` | 자식에서 부모로 전달, 기본 동작 막기 |
| `P5_State.jsx` | 0보다 작아지지 않는 카운터 |
| `P6_Conditional.jsx` | 선택에 따라 다른 목록 표시 |
| `P7_Form.jsx` | 폼 입력값 확인과 등록 |
| `P8_Immutable.jsx` | 할 일 추가, 완료 전환, 삭제 |

문제와 기본 코드는 수업에서 받은 것이고, TODO 아래의 코드가 풀이입니다. 실습을 골라 보는 화면은 `src/App.jsx`, 테스트는 `src/practice.test.jsx`에 있습니다.

## 실행 방법

```bash
npm install
npm run dev    # http://localhost:5173
npm test
```
