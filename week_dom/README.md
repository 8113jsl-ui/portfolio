# JavaScript DOM 다루기

> 요소를 선택하고, 바꾸고, 만들고, 지우는 DOM 문제 37개를 브라우저에서 풀어 본 실습

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 문제 정의

HTML은 한 번 그려지면 그대로입니다. 버튼을 눌렀을 때 글자를 바꾸거나 목록에 항목을 추가하려면 JavaScript가 화면의 요소를 **찾아서 고칠 수 있어야** 합니다. 이때 어떤 방법으로 찾느냐에 따라 돌려받는 값(요소 하나, 실시간 목록, 고정된 목록)이 달라서, 차이를 모르면 오류가 나거나 일부만 지워집니다.

## 해결

- **선택**: `getElementById`, `getElementsByClassName`, `getElementsByTagName`, `querySelector`, `querySelectorAll`을 같은 유형의 문제로 비교했습니다.
- **이벤트**: 버튼 클릭으로 글자 변경, 입력값 반영, 다크모드 전환을 만들었습니다.
- **실시간 목록과 고정 목록**: 요소를 추가하거나 지우면서 `HTMLCollection`과 `NodeList`의 길이를 비교했습니다.
- **트리 탐색**: 클릭한 버튼의 부모 카드만 찾아 그 안의 이미지만 바꿨습니다.
- **생성과 추가**: `createElement`로 만든 요소를 `appendChild`, `prepend`, `DocumentFragment`로 넣었습니다.

## 설계도

```mermaid
flowchart LR
    H["HTML 문서"] --> D[("DOM 트리")]
    D --> S{"요소 선택"}
    S -->|"getElementById<br/>querySelector"| ONE["요소 1개<br/>없으면 null"]
    S -->|"getElementsBy…"| LIVE["HTMLCollection<br/>실시간 반영"]
    S -->|"querySelectorAll"| STATIC["NodeList<br/>고정된 목록"]
    ONE & LIVE & STATIC --> E["글자 · 스타일 · 클래스 변경<br/>추가 · 삭제"]
    EV(["클릭 이벤트"]) --> E
    E --> D
```

## 정량 성과

문제 묶음 94개 중 직접 푼 37개만 올렸습니다. Chrome에서 모두 열고 버튼까지 눌러 확인했습니다.

| 폴더 | 푼 문제 | 실행 결과 |
|---|---|---|
| `01_getElementById` | 6 / 6 | 오류 없음 |
| `02_getElementsByClassName` | 6 / 6 | 오류 없음 |
| `03_getElementsByTagName` | 1 / 6 | **1개 `TypeError`** |
| `04_querySelector` | 6 / 6 | 오류 없음 |
| `05_querySelectorAll` | 2 / 6 | 오류 없음 |
| `06_HTMLCollection_vs_NodeList` | 5 / 6 | 오류 없음 |
| `10_DOM_트리_탐색` | 5 / 5 | 오류 없음 |
| `11_요소_생성과_추가` | 6 / 6 | 오류 없음 |

37개 중 36개가 오류 없이 실행됩니다. 오류는 없지만 문제의 요구와 결과가 다른 곳은 [STUDY.md](STUDY.md#2-막혔던-곳과-실수)에 적었습니다.

## 기술 스택

HTML, CSS, JavaScript (라이브러리 없음)

## 파일 구성

| 폴더 | 내용 |
|---|---|
| `01_getElementById/` | 글자·색 변경, 버튼 클릭, 입력값 반영, 다크모드, 실시간 시계 |
| `02_getElementsByClassName/` | 여러 요소 한꺼번에 바꾸기, 번호 붙이기, 마우스 강조 |
| `03_getElementsByTagName/` | 태그 이름으로 선택 |
| `04_querySelector/` | CSS 선택자로 1개 선택, 없는 요소 처리 |
| `05_querySelectorAll/` | CSS 선택자로 전부 선택 |
| `06_HTMLCollection_vs_NodeList/` | 실시간 목록과 고정 목록 비교, 안전한 삭제 |
| `10_DOM_트리_탐색/` | 부모·자식·형제 찾기, `children`과 `childNodes` |
| `11_요소_생성과_추가/` | 요소 만들기, 맨 앞·맨 뒤 추가, `DocumentFragment` |

문제 설명(HTML 주석과 기본 화면)은 수업에서 받은 것이고, `<script>` 안의 풀이와 주석이 제가 쓴 부분입니다. 폴더 번호 07~09, 12~16은 아직 풀지 않아 올리지 않았습니다.

## 실행 방법

설치할 것은 없습니다. HTML 파일을 브라우저로 열고, 콘솔 출력 문제는 F12 → Console 탭에서 확인합니다.
