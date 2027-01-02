<div align="center">

# AI 서비스 개발 학습 포트폴리오

LLM·RAG부터 Python 객체지향, 네트워크, FastAPI 백엔드까지<br>
**현대 AI Insight Campus · AI 서비스 개발 과정**에서 직접 작성한 코드와 학습 기록

![Last commit](https://img.shields.io/github/last-commit/8113jsl-ui/portfolio?style=flat-square)
![Commit activity](https://img.shields.io/github/commit-activity/m/8113jsl-ui/portfolio?style=flat-square&label=commits%2Fmonth)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)

</div>

## 📌 소개

수업에서 만든 실습·과제를 주제별 `week_*` 폴더로 정리한 저장소입니다.
완성된 코드만 올리지 않고, **각 폴더에 무엇을 왜 만들었는지(README)와 어떻게 공부했는지(STUDY.md)를 함께** 남깁니다.

- 폴더마다 **문제 정의 → 해결 → 설계도 → 정량 성과** 순서의 README
- 막혔던 곳과 실수, 예측 퀴즈 결과를 적은 **STUDY.md** (작성 중)
- 파일 하나에 커밋 하나, [Conventional Commits](https://www.conventionalcommits.org/ko/v1.0.0/) 규칙

## 🗺️ 학습 로드맵

실제로 공부한 순서(원본 파일 날짜 기준)입니다.

<p align="center">
  <img src="docs/diagrams/roadmap.svg" alt="학습 로드맵: LLM·RAG → AI 서비스 → Python OOP → 네트워크 → 백엔드·DB" width="900">
</p>

> 구조도는 [D2](https://d2lang.com)로 그렸습니다. 원본: [`docs/diagrams/roadmap.d2`](docs/diagrams/roadmap.d2)

## 📖 무엇을 배웠고, 어디서 막혔고, 어떻게 이해했나

각 폴더의 STUDY.md에서 핵심만 뽑았습니다. 모두 **실제 코드·내 주석·실행 출력에 남은 내용**입니다.
정리가 끝난 주제부터 순서대로 추가하고 있습니다.

### 클래스·객체 · 생성자·소멸자 → [STUDY.md](week_class_object/STUDY.md)

| | 내용 |
|---|---|
| **배운 것** | 클래스는 설계도, 객체는 실물. `__init__`에서 값을 검사하고, `__del__`은 객체를 가리키는 이름표(참조)가 0개가 될 때 실행된다. 공유할 값은 클래스 변수, 객체마다 다른 값은 인스턴스 변수로 나눈다 |
| **막힌 곳** | 소멸 시점 예측 퀴즈에서 5개 상황 중 2개를 틀림 (생성에 실패한 객체는 접속자 수를 줄이지 않는다는 점, `del alias`가 지운 것이 원본의 **두 번째 이름표**라는 점을 놓침). f-string에 변수 대신 글자를 써서 `[서비스명] 연결 시작`이 그대로 출력됐는데 자동 채점은 통과함 |
| **이해한 방법** | `del`, 재할당, 함수 종료 세 상황을 각각 실행해 소멸 메시지 순서를 직접 확인. 퀴즈에 적은 내 답: *"self는 메서드를 부른 객체의 참조값"*. 채점 통과와 예상 출력은 다르다는 것을 알고, 출력을 직접 비교하는 습관을 들임 |

### 접근 제어 · 객체 관계 → [STUDY.md](week_access_control/STUDY.md)

| | 내용 |
|---|---|
| **배운 것** | 같은 성적표를 딕셔너리 → 함수 → 클래스로 다시 만들며 리팩터링. `Company → Department → Employee → Salary` has-a 구조의 ERP 모델. `_`(protected)와 `__`(private), 이름 맹글링, getter/setter, `@property` |
| **막힌 곳** | 출력 예측 퀴즈에서 `box._Box__c`가 `AttributeError`라고 예측했지만 실제로는 `3`이 출력됨. 테스트가 부르지 않은 `is_pass()`가 60점 미만일 때 `False`가 아닌 `None`을 돌려주는 것도 뒤늦게 발견 |
| **이해한 방법** | `__dict__`를 찍어 `__balance`가 `_BankAccount__balance`로 저장되는 것을 확인. 내 설명: *"`c.__count = 100`이 아닌 `_Counter__count = 100`으로 해야 진짜 값이 바뀐다"* → private은 완전 차단이 아니라 **이름을 바꿔 실수를 막는 장치** |

### 상속 → [STUDY.md](week_inheritance/STUDY.md)

| | 내용 |
|---|---|
| **배운 것** | 공통 코드를 부모 `ApiClient`로 옮기고 자식은 `super().__init__()`으로 서비스명만 고정한 뒤 `ask()`만 오버라이딩. 부모의 `say()`는 한 번만 쓰고 자식은 `_reply()`만 바꾸는 구조. RPG 과제(클래스 13개)에서 "~이다"는 상속, "~를 가진다"는 포함으로 나눠 설계 → `5턴 만에 보스 처치! Lv.4` |
| **막힌 곳** | 추가 문제 2·3에서 출력은 맞았지만 자식 생성자에서 `super().__init__(name)`을 빼먹어 `x`, `y` 속성이 없는 객체가 만들어지는 구조였음. 부모가 없는 클래스에서 `super().power = power`를 쓴 코드도 남아 있었음. 부모와 같은 이름을 다시 정의한 것에 "오버로딩"이라고 주석을 단 개념 혼동도 있었음 |
| **이해한 방법** | 자식에서 `__init__`을 새로 만들고 실행해 `'Dog' object has no attribute 'name'` 에러를 직접 확인. `__dict__`로 `__priv`가 `_Parent__priv`로 저장되는 것을 보고 정리: *"protected를 사용하는 이유: 자식 클래스에서 쉽게 사용할 수 있게 하려고!"*. `C.__mro__`를 돌려 *"C → B → A → object, object는 상속구조의 최종 루트"* 확인 |

### 다형성 → [STUDY.md](week_polymorphism/STUDY.md)

| | 내용 |
|---|---|
| **배운 것** | 같은 이름의 메서드를 자식마다 다르게 만들면 `for p in payments: p.fee()` 한 줄로 종류를 묻지 않고 처리된다. 결제 수단 정산 리팩터링에서 새 결제 수단 추가 시 **반복문 0줄 수정**(클래스 1개 + 리스트 1줄). 구현 누락은 `NotImplementedError`(호출할 때)보다 `@abstractmethod`(객체를 만들 때)가 더 일찍 잡는다 |
| **막힌 곳** | 추상 클래스 버전 `settle_amount()`에 `return`을 빠뜨려 `None`이 나올 구조를 만듦. 부모 메서드 하나를 틀리면 모든 자식이 같이 틀린다는 것을 확인. 개념 실습 일부(도형·AI 라우터·챗봇 매니저)와 쇼핑몰 실습 후반은 아직 미완 |
| **이해한 방법** | `Fish`에 `speak()`를 만들지 않고 실행해 부모 메서드가 조용히 실행되는 것을 확인. 내 답: *"에러도 경고도 없이 부모의 메서드를 실행했다"*. 덕 타이핑은 *"부모가 다르고 상속관계가 없어도, 메서드 이름만 같으면 실행한다"*로 정리. 정사각형 예제에서 넓이 `20` 대신 `16`이 나오는 것으로 LSP를 이해 |

### TCP → [STUDY.md](week_tcp_socket/STUDY.md)

| | 내용 |
|---|---|
| **배운 것** | `bind → listen → accept → recv/sendall` 서버 흐름, `\n` 구분자와 4바이트 길이 헤더 두 가지 메시지 구분 방식, 스레드로 여러 클라이언트 처리, `lock`으로 공유 변수 보호, 채팅 브로드캐스트 |
| **막힌 곳** | `read_line()`이 줄바꿈을 받아도 끝나지 않음. 설명문의 `b"\\n"`(역슬래시+n, 2바이트)을 그대로 복사해서 실제 줄바꿈 `b"\n"`과 다른 값을 찾고 있었음 (HTTP 요청의 `\\r\\n`도 같은 실수). TODO 아래 `raise NotImplementedError`를 지우지 않아 서버가 멈추는 실수도 여러 파일에서 반복 |
| **이해한 방법** | TCP는 스트림이라 `send` 횟수와 `recv` 횟수가 같지 않다 → 남은 조각을 버퍼에 보관해야 한다. 내 주석: *"남은 버퍼를 자르지 않고, 다음 호출 때 사용하겠다 → !!!매우 중요!!!"* (`b"TIME\nCA"` + `b"L\n"` → `CALC`). 닉네임 확인과 등록을 **lock 하나 안에서** 해야 두 스레드가 같은 이름을 통과하지 않는다는 것도 정리 |

## 📂 프로젝트

### ① LLM · RAG

| 폴더 | 내용 | 기술 |
|---|---|---|
| [week_llm_chatbot](./week_llm_chatbot) | LangChain LCEL로 LLM 처리 흐름을 체인으로 구성, CLI 페르소나 챗봇 | LangChain(LCEL), OpenAI API |
| [week_rag_chatbot](./week_rag_chatbot) | 의미 검색 + BM25를 RRF로 합치고 리랭커로 재정렬, 소득세법 멀티 RAG 챗봇 | LangChain, 벡터 DB, BM25, Reranker |
| [week_rag_parser](./week_rag_parser) | PDF 유형(텍스트/스캔) 판별 후 Unstructured API로 파싱 | PyMuPDF, Unstructured |
| [week_multimodal_rag](./week_multimodal_rag) | PDF의 텍스트·표·이미지를 분리·요약하고 다중 벡터 검색으로 답변 | LangChain, Unstructured, GPT-4o Vision, MultiVectorRetriever |

### ② AI 서비스

| 폴더 | 내용 | 기술 |
|---|---|---|
| [week_fashion_rag](./week_fashion_rag) | 이미지와 텍스트를 함께 검색해 패션 아이템을 추천하는 멀티모달 RAG | CLIP, 벡터 DB, OpenAI API |
| [week_streamlit](./week_streamlit) | FashionRAG를 검색형·채팅형 웹 화면으로 서비스 | Streamlit, CLIP, OpenAI API |

### ③ Python 객체지향

| 폴더 | 내용 | 상태 |
|---|---|---|
| [week_class_object](./week_class_object) | 클래스·객체, 생성자·소멸자, 자원 정리 (`with`) | ✅ |
| [week_access_control](./week_access_control) | public/protected/private, getter·setter, has-a 관계(ERP 모델) | ✅ |
| [week_inheritance](./week_inheritance) | 상속과 오버라이딩, RPG 과제 | ✅ |
| [week_polymorphism](./week_polymorphism) | 공통 인터페이스로 if-elif 없이 여러 객체 처리 | ✅ |
| week_solid_design_pattern | SOLID 원칙과 디자인 패턴 | 🕒 업로드 예정 |

### ④ 네트워크

| 폴더 | 내용 | 상태 |
|---|---|---|
| [week_tcp_socket](./week_tcp_socket) | 소켓 기초 → 줄 단위 프로토콜 → 멀티 클라이언트 → 채팅 서버 (`socket`, `threading`) | ✅ |

### ⑤ 백엔드 · DB

| 폴더 | 내용 | 상태 |
|---|---|---|
| [week_fastapi_memo](./week_fastapi_memo) | 첫 FastAPI 서버 → 메모 CRUD → 로그인·세션 → 사용자별 메모 → 예외 처리 (LAB 0~5) | ✅ |
| [week_fastapi_basic](./week_fastapi_basic) | 라우팅, 경로·쿼리 매개변수, Pydantic 요청 검증 | ✅ |
| [week_fastapi_mysql](./week_fastapi_mysql) | PyMySQL로 회원 관리(v1 한 파일 → v2 계층 분리)와 상품 재고 과제 | ✅ |
| [week_sqlalchemy_orm](./week_sqlalchemy_orm) | SQLAlchemy 모델, `Depends` 세션 주입, 입력·조회 패턴 | ✅ |
| [week_nodejs_server](./week_nodejs_server) | Node.js `http` 서버 → Express → 게시판 API, 동기·비동기 부하 비교 | ✅ |
| [fastapi_basic](./fastapi_basic) | 스레드와 Lock, FastAPI threadpool, JWT 로그인과 Refresh Token, 회원 관리 MySQL | ✅ |

### ⑥ 프론트엔드

| 폴더 | 내용 | 상태 |
|---|---|---|
| [week_react](./week_react) | React 컴포넌트, props, state, 폼, 불변성 (실습 8개, 테스트 10개) | ✅ |
| [week_javascript](./week_javascript) | 콜백, 클로저, 검색·정렬·장바구니 미니 쇼핑몰, Promise 체이닝 | ✅ |
| [week_dom](./week_dom) | JavaScript로 요소 선택·변경·탐색·생성, 실시간 목록과 고정 목록 비교 (문제 37개) | ✅ |

> 🕒 표시는 매일 순서대로 커밋하고 있는 폴더입니다. 올라가면 링크가 생깁니다.

## 🛠️ 기술 스택

| 분야 | 기술 |
|---|---|
| 언어 | ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) |
| LLM · RAG | ![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square&logo=langchain&logoColor=white) ![OpenAI](https://img.shields.io/badge/OpenAI_API-412991?style=flat-square&logo=openai&logoColor=white) ![CLIP](https://img.shields.io/badge/CLIP-555555?style=flat-square) ![Unstructured](https://img.shields.io/badge/Unstructured-555555?style=flat-square) |
| 백엔드 · DB | ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white) ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white) ![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white) |
| 프론트엔드 · 도구 | ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white) ![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=flat-square&logo=jupyter&logoColor=white) ![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white) |

## 🗂️ 폴더 구조

```text
portfolio/
├── README.md                ← 지금 보고 있는 파일
├── docs/diagrams/           ← 구조도 원본(.d2)과 이미지(.svg)
├── week_<주제>/
│   ├── README.md            ← 문제 정의 · 해결 · 설계도 · 정량 성과
│   ├── STUDY.md             ← 배운 개념 · 실수와 원인 · 퀴즈 기록
│   ├── NOTES.md             ← 날짜별 수업 정리
│   └── *.py / *.ipynb       ← 실습 코드
└── fastapi_basic/           ← FastAPI 심화 실습 (스레드 · 인증 · MySQL)
```

## 📝 기록 규칙

| 항목 | 규칙 |
|---|---|
| 커밋 | 파일 1개 = 커밋 1개, `feat(oop): ...`, `docs(rag): ...` 같은 Conventional Commits |
| 보안 | API 키·비밀번호는 `.env`에만 저장(저장소에 올리지 않음), 코드에는 `YOUR_API_KEY` 같은 자리 표시자 |
| 개인정보 | 실습 데이터의 실명·연락처·내부 IP는 가명·`XX`로 대체 |
| 근거 | STUDY.md는 실제 코드·주석·실행 출력에 남은 내용만 기록 |

## ▶️ 실행 방법

각 폴더의 README에 실행 방법이 있습니다. 공통 준비:

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt # 폴더에 있는 경우
```

OpenAI·Unstructured API 키나 DB 접속 정보가 필요한 폴더는 `.env` 파일을 만들어 값을 넣은 뒤 실행합니다.
