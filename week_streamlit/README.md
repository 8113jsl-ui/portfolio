# FashionRAG Streamlit 앱

> 노트북으로 만든 FashionRAG를 검색형·채팅형 웹 화면으로 옮긴 실습

수업에서 배운 내용은 [NOTES.md](NOTES.md)에, 원래 노트북은 [week_fashion_rag](../week_fashion_rag/)에 있습니다.

## 문제 정의

노트북은 코드를 아는 사람만 쓸 수 있어 웹 화면이 필요합니다. 그런데 Streamlit은 버튼을 누를 때마다 **파일을 처음부터 다시 실행**합니다. 그대로 만들면 약 600MB인 CLIP 모델을 매번 다시 불러오고, 대화 기록이 사라지고, 다른 버튼만 눌러도 AI를 또 호출해 비용이 듭니다.

## 해결

- **로직과 화면 분리**: 검색·번역·답변은 `fashion_rag_core.py`에 모으고, 화면 3개가 같은 모듈을 불러 씁니다.
- **`st.cache_resource`**: CLIP·벡터 DB 연결과 체인을 한 번만 만들어 다시 씁니다. 체인은 고른 비전 모델별로 따로 저장됩니다.
- **`st.session_state`**: 질문 기록과 "데이터 준비 끝" 표시를 다시 실행돼도 남깁니다.
- **`st.form`**: 제출 버튼을 눌렀을 때만 AI를 호출하고, 제출하면 입력 칸을 비웁니다.
- **콜백**: 이미지 저장·색인 함수에 진행 상황을 알리는 함수를 넘겨 화면에서는 진행 막대로 보여 줍니다.
- **키가 없을 때**: 긴 오류 대신 안내 문장을 보여 주고 멈춥니다.

## 설계도

```mermaid
flowchart TD
    U(["사용자"]) --> A["app.py<br/>검색형"] & B["app_chat.py<br/>채팅형"] & P["app_practice.py<br/>사진 검색만"]
    A & B --> ASK["core.ask()"]
    P --> QDB
    subgraph CORE["fashion_rag_core.py"]
        ASK --> T1["① 영어로 번역"] --> QDB["② CLIP 사진 검색<br/>query_db()"]
        QDB --> F["③ 사진 2장 Base64"] --> V["④ 비전 모델 답변"] --> T2["⑤ 한국어로 번역"]
    end
    QDB <--> DB[("Chroma<br/>이미지 500장")]
    T2 --> R(["사진 + 조언"])
```

`app_practice.py`는 `query_db()`까지만 쓰므로 OpenAI를 호출하지 않습니다.

## 정량 성과

| 항목 | 결과 |
|---|---|
| 벡터 DB 이미지 | 500장 (노트북 출력) |
| 이미 등록된 상태에서 다시 실행 | 새로 저장 0장, 새로 등록 0장 (노트북 출력) |
| 가을 트렌치코트 질문의 검색 거리 | 0.7141, 0.7232 (노트북 출력) |
| 같은 핵심 모듈을 쓰는 화면 | 3개 |
| `app_practice.py` 실습 | TODO 3개 작성 |
| `hello_app.py` 버튼 2번 클릭 | 일반 변수는 1 그대로, `session_state`는 2로 누적 (AppTest 실행) |

> 캐시를 쓰기 전과 후의 속도는 재지 않았습니다.

## 알려진 문제

- `FashionRAG_Streamlit_수업.ipynb`의 `hello_app.py` 저장 셀에는 `submitted = st.form_submit_button("제출")` 줄이 밀린 문법 오류가 남아 있습니다. `hello_app.py` 파일은 고쳤지만, 노트북의 이 셀을 다시 실행하면 **오류가 있는 코드로 덮어써집니다.**
- `app_practice.py`는 사진을 준비하는 단계가 없어서, `app.py`나 `app_chat.py`를 먼저 실행해 벡터 DB를 만들어 둬야 합니다.

## 기술 스택

Python, Streamlit, OpenCLIP, Chroma, LangChain(LCEL), OpenAI API(`gpt-4o-mini`, `gpt-4o` 선택 가능)

## 파일 구성

| 파일 | 내용 |
|---|---|
| `fashion_rag_core.py` | 데이터 준비, 사진 검색, 번역·비전 체인, `ask()` |
| `app.py` | 검색형 화면 (이전 질문은 접어서 표시) |
| `app_chat.py` | 채팅형 화면 (말풍선) |
| `app_practice.py` | CLIP만 쓰는 사진 검색기 실습 (OpenAI 비용 없음) |
| `hello_app.py` | Streamlit 다시 실행·캐시·폼 원리 예제 |
| `FashionRAG_Streamlit_수업.ipynb` | 위 파일들을 만들고 실행한 수업 노트북 |
| `NOTES.md` | 수업 정리 |

## 실행 방법

```bash
pip install streamlit "chromadb==1.5.9" open-clip-torch pillow datasets langchain-core langchain-openai python-dotenv
```

이 폴더에 `.env` 파일을 만들고 키를 넣습니다. (`.env`는 커밋하지 않습니다)

```
OPENAI_API_KEY=YOUR_API_KEY
```

```bash
streamlit run app.py            # 검색형
streamlit run app_chat.py       # 채팅형
streamlit run app_practice.py   # 사진 검색만 (app.py를 한 번 실행한 뒤)
```

처음 실행하면 CLIP 모델과 사진 500장을 내려받아 시간이 걸립니다.
