# 스터디 노트: JavaScript DOM

DOM 문제 37개의 풀이 코드와 제가 남긴 주석, Chrome에서 실행한 결과를 근거로 정리했습니다.

## 1. 배운 개념

### 요소를 선택하는 방법

| 방법 | 돌려주는 값 | 요소가 바뀌면 |
|---|---|---|
| `getElementById('id')` | 요소 1개 또는 `null` | - |
| `querySelector('선택자')` | 맞는 것 중 첫 번째 1개 또는 `null` | - |
| `getElementsByClassName` · `getElementsByTagName` | `HTMLCollection` | 실시간 반영 |
| `querySelectorAll('선택자')` | `NodeList` | 반영 안 됨 |

- `querySelector`에는 CSS 선택자를 그대로 씁니다. 내 주석: "클래스라서 -> .btn". 아이디는 `#main-title`, 조합은 `#container .highlight`입니다.
- 없는 요소를 찾으면 `null`이 들어오므로 `if (target !== null)`로 확인하고 씁니다.

### 실시간 목록과 고정 목록
- `<p>` 2개를 두 방법으로 찾아 둔 뒤 하나를 더 추가하고 길이를 출력하니 `HTMLCollection`은 **3**, `NodeList`는 **2**였습니다.
- 내 주석: "HTMLCollection은 실시간 반영되지만 / Nodelist는 정적 컬렉션이라서 반영되지 않는다 (스냅샷, 박제)"
- 다만 `childNodes`는 `NodeList`인데도 실시간으로 바뀝니다. 내 주석: "querySelectorAll과 달리 -> childNodes : live".
- `const`로 만든 요소의 속성을 바꿀 수 있는 이유도 적어 뒀습니다. "주소값을 고정하는 거지, 속성까지 고정하진 않는다."

### 반복하면서 지우기
실시간 목록을 앞에서부터 지우면 지울 때마다 번호가 당겨져 일부가 남습니다. 해결 방법으로 세 가지를 썼습니다.
1. `querySelectorAll`로 고정된 목록을 받아 `forEach`로 지우기
2. `while (list.length > 0)`로 항상 첫 번째를 지우기
3. `Array.from()`으로 배열에 복사한 뒤 지우기

### 이벤트와 스타일
- 다크모드는 `isDark` 변수에 현재 상태를 기억해 두고 클릭할 때마다 뒤집었습니다.
- 색을 바꿀 때는 `style`에 직접 넣는 방법과, CSS에 클래스를 만들어 두고 `classList.add` · `toggle`로 붙이는 방법을 모두 써 봤습니다.
- 마우스를 올렸을 때 강조하는 문제는 `mouseover`·`mouseout` 코드를 먼저 쓴 뒤, CSS `:hover`만으로 바꿨습니다. JavaScript가 필요 없는 경우도 있었습니다.

### 트리 탐색
- `btn.parentNode`로 부모, `previousElementSibling`으로 앞 형제를 찾습니다.
- 카드 이미지 문제에서는 클릭한 버튼의 부모 카드 안에서만 `querySelector('img')`를 해서, 첫 번째 카드를 눌렀을 때 그 카드만 `new.jpg`로 바뀌는 것을 확인했습니다.
- `children`은 요소만, `childNodes`는 줄바꿈 같은 공백 텍스트도 셉니다. 줄바꿈이 있는 목록은 5개로 세지만, HTML을 한 줄로 붙여 쓰니 2개가 됐습니다.
- `for...of`와 `for...in`도 비교했습니다. 목록은 `of`, 객체의 키는 `in`이나 `Object.entries()`로 돌립니다.

### 요소 만들기
- `createElement` → `textContent` → `appendChild`(맨 뒤) 또는 `prepend`(맨 앞) 순서입니다.
- `DocumentFragment`는 화면에 붙기 전의 임시 상자입니다. 여기에 모두 담고 마지막에 한 번만 붙입니다. 1,000개 추가 문제도 이 방법으로 완성했습니다.

## 2. 막혔던 곳과 실수

코드는 풀 때 그대로 두고, 실행해서 찾은 문제를 적었습니다.

| 파일 | 증상 | 원인 | 고치는 법 |
|---|---|---|---|
| 03 문제01 | `TypeError: Cannot set properties of undefined (setting 'color')`, 글자 색이 안 바뀜 | `getElementsByTagName`은 목록을 돌려주는데 요소 하나처럼 `pTag.style`을 씀 | `for (const p of pTag) p.style.color = 'green'` |
| 06 문제06 | 두 번째 출력이 숫자 4가 아니라 빈 `NodeList` | 괄호 위치 실수. `'.item.length'`를 선택자로 넣음 | `document.querySelectorAll('.item').length` |
| 06 문제01 | 목록은 출력했지만 `.length`가 빠짐 | 요구 사항 누락 | `console.log(coll.length)` 추가 |
| 06 문제03 | `while`문이 실제로는 할 일이 없음 | 바로 위 `forEach`가 이미 `<li>`를 모두 지움 | 방법을 하나씩만 켜서 확인 |
| 02 문제05·06 | 파란색·빨간색 대신 `olive`, `yellowgreen` | 요구한 색과 다르게 씀 | 문제의 색으로 수정 |
| 11 문제05, 04 문제03 | "새 댓글" (요구: "새 댓글입니다"), 끝에 마침표 추가 | 글자를 그대로 옮기지 않음 | 요구한 글자로 수정 |
| 10 문제03 | 태그 이름이 아니라 요소 자체를 출력 | `key.tagName` 대신 `key`를 출력 | `console.log(key.tagName)` |
| 01 문제06 | 시계 옆에 `// 시스템 시간을…` 글자가 화면에 보임 | HTML 본문에 JavaScript 주석을 씀 | `<!-- -->`로 쓰기 |
| 01 문제06 주석 | `padStart(2, '0')`를 "앞 2자리만 가져옴"이라고 적음 | 개념을 잘못 이해함 | 2자리가 되도록 **앞을 0으로 채우는** 함수 |
| 05 문제02, 11 문제06 | 동작은 하지만 `for (i = 0; …)`가 전역 변수를 만듦 | `let`을 빠뜨림 | `for (let i = 0; …)` |

가장 크게 남은 것은 **"목록인지 요소 하나인지"를 구분하는 것**입니다. 03 문제01과 06 문제06 모두 선택한 결과의 종류를 확인하지 않아 생긴 실수였습니다.

## 3. 다음에 할 것
- 03 문제01과 06 문제06을 고치고 다시 실행하기
- 06 문제05(뒤에서부터 지우기)를 풀고 왜 안전한지 주석으로 적기
- 11 문제06의 두 방법을 각각 실행해 걸린 시간을 `performance.now()`로 비교하기
- 안 푼 07~09, 12~16번 폴더 이어서 풀기
