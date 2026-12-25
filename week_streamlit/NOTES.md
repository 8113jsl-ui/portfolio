# 수업 정리: Streamlit 웹앱 (11/10)

수업 녹음을 다시 들으며 정리한 노트입니다. 폴더 구성과 실행 방법은 [README.md](README.md)에 있습니다.

## 한눈에 보기

| 날짜 | 배운 것 |
|---|---|
| 11/10(화) 오전 | 로직과 화면 나누기(MVC, 식당 비유), `%%writefile`로 core 모듈 만들기, 콜백, `ask()` 5단계 |
| 11/10(화) 오후 | 재실행 구조와 `session_state`·`cache_resource`·`form`, hello 미니앱, 서버 켜고 끄기, 와이어프레임, CLIP 이미지 검색기 실습 |

전날 만든 패션 RAG 노트북([week_fashion_rag](../week_fashion_rag/))을 화면과 연결하는 날이었어요. 수업 노트북은 [FashionRAG_Streamlit_수업.ipynb](FashionRAG_Streamlit_수업.ipynb)예요.

## 11/10 오전: 주방과 홀을 나누기

### MVC와 식당 비유
- 프로젝트는 그대로 두고 **아키텍처만 계속 바뀐다**는 설명으로 시작했어요. 화면은 Streamlit에서 웹 프레임워크로, 백엔드는 FastAPI와 DB로 확장돼 가요.
- **MVC**
  - Model: 비즈니스 로직(어제 만든 함수들)
  - View: 화면
  - Controller: 요청을 받아 어느 로직으로 보낼지 나누는 분기 처리기
- 식당 비유로 정리했어요.
  - 손님 = 웹 브라우저
  - 홀 직원 = [app.py](app.py) (주문 받고 서빙하는 화면)
  - 주방 = [fashion_rag_core.py](fashion_rag_core.py) (사진 찾기, 답변 만들기)
  - 냉장고·창고 = 사진 폴더와 Chroma DB
  - 노트북 = 맛보기(단계별 검수)
- 홀과 주방을 나누면 화면이 바뀌어도 로직을 안 고치고, 로직이 바뀌어도 화면에 영향이 없어요.
- 실무는 노트북이 아니라 `.py`로 작업해요. 노트북은 단계별 결과를 확인하는 용도예요.

### core 모듈 만들기
- 노트북 셀 첫 줄에 `%%writefile 파일명`을 쓰면 셀이 **실행되지 않고 파일로 저장**돼요.
- 처리 진행 상황을 알려 주는 **콜백** 함수를 넘겨요. 노트북에서는 `print`, 웹앱에서는 `st.progress`로 보여 줘요. 기다리는 사람은 아무 반응이 없으면 멈춘 건지 알 수 없으니까요.
- `ask()` 하나로 5단계를 묶었어요: 한국어 질문 → 영어 번역 → CLIP으로 닮은 사진 2장 검색 → 비전 모델에 사진 + 질문 → 한국어 번역.
- `import fashion_rag_core as core` 후 `importlib.reload(core)`로 수정 내용을 반영하고, `core.__file__`로 파일 위치를 확인했어요.
- 앱을 켤 때 기다리지 않게 사진 준비, CLIP 로딩, 임베딩 등록을 **미리 해 두는** 것도 배웠어요.

## 11/10 오후: Streamlit의 동작 원리

### 버튼을 누르면 전체가 다시 실행된다
- Streamlit은 버튼을 누를 때마다 **스크립트 전체가 처음부터 다시 실행**돼요. 그래서 일반 변수는 매번 초기화돼요.
- 그걸 해결하는 도구 세 가지:
  - **`st.session_state` = 개인 사물함**: 접속자마다 따로 있고, 다시 실행돼도 남아요. 서버가 접속자마다 세션 ID를 주고 서버 안에 공간을 만들어 두는 방식이에요.
  - **`st.cache_resource` = 공용 냉장고**: 모델이나 DB 연결처럼 무거운 객체를 한 번 만들어 모두가 같이 써요. 데이터 캐시는 `st.cache_data`예요.
  - **`st.form` = 편지 봉투**: 한 글자 칠 때마다 실행되지 않게, 다 적고 제출 버튼을 누를 때 한 번만 실행해요.
- 이 차이를 보여 주는 예제가 [hello_app.py](hello_app.py)예요. 일반 `count`는 늘 같은 값이고 `st.session_state.count`는 누적돼요. 3초 걸리는 가짜 모델은 처음만 느리고 그다음은 캐시에서 바로 나와요. 새로고침(F5)하면 세션 값도 초기화돼요.
- 자주 쓰는 요소: `set_page_config`, `title`·`write`·`markdown`·`caption`, `text_input`·`button`·`selectbox`·`slider`, `sidebar`·`columns`·`expander`, `spinner`·`progress`·`success`·`error`, `image`

### 서버 켜고 끄기
- 손님이 들어오려면 가게 문(서버)을 열어야 해요. 포트는 가게 호수라서 같은 포트에 두 앱을 띄울 수 없어요. 1~1023은 시스템 포트예요.
- `subprocess.Popen`으로 `streamlit run`을 **백그라운드 프로세스**로 띄우고, `--server.headless true`로 브라우저 확인 질문 없이 실행해요.
- 띄운 뒤에는 헬스체크 URL을 1초 간격으로 열어 보며 서버가 준비됐는지 기다리고, 끌 때는 `terminate()`를 써요.
- 서버는 요청 하나에 응답 하나이고, 접속하면 request와 response 객체가 짝으로 만들어진다는 것도 다시 짚었어요.

### 패션 앱 화면
- 화면을 짜기 전에 **와이어프레임을 먼저** 그리는 게 좋다고 했어요. 사이드바(모델 선택, 기록 지우기), 질문 입력(form), 결과(사진 2장을 columns로, 답변 박스), 이전 질문(expander)으로 구성했어요.
- [app.py](app.py) 순서: `set_page_config` → API 키 → 사이드바 → `session_state` 준비 → 체인을 `cache_resource`로 → `ask`를 try/except로 호출 → 출력
- 화면 코드를 전부 외우라는 게 아니라, 서버와 화면이 어떻게 이어지는지 기본 틀을 알라는 취지였어요.

### 실습: CLIP만으로 이미지 검색기
- OpenAI 없이 CLIP과 임베딩만으로 TODO를 채우는 검색기 앱이었어요 → [app_practice.py](app_practice.py)
  - `@st.cache_resource`로 컬렉션을 한 번만 만들고 `st.spinner`로 로딩 표시
  - 사이드바 슬라이더로 검색할 이미지 수(최대 6, 기본 3)를 고름
  - `collection.query(query_texts=[query], n_results=n)` 결과를 `st.columns`와 `zip`으로 나란히 출력
  - `st.session_state.searches`에 같은 검색어는 두 번 적지 않음
- 모델이 로컬에 있으면 **API 없이도** 검색 서비스를 만들 수 있어서 토큰 비용을 아낄 수 있어요.
- 선택 확장으로 `st.chat_input`·`st.chat_message` 채팅 화면, `st.file_uploader`로 비슷한 사진 찾기가 소개됐어요. 채팅형 화면은 [app_chat.py](app_chat.py)예요.
- 오늘의 핵심은 서버를 띄우고, 서버가 처리한 결과를 브라우저에 렌더링하는 방법이었어요. 다음 날부터 FastAPI 세팅으로 넘어갔어요.

## 기억해 둘 말
- "session_state는 개인 사물함, cache_resource는 모두가 쓰는 냉장고."
- "서버에는 IP와 포트가 반드시 필요하다."
- "브라우저는 서버가 보낸 응답을 해석해서 렌더링하는 것이다."
