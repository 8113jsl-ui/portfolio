# FashionRAG · 멀티모달 패션 추천

> 한국어로 질문하면 비슷한 패션 사진을 찾고, 그 사진을 근거로 스타일링 조언을 하는 멀티모달 RAG

수업에서 배운 내용은 [NOTES.md](NOTES.md)에, 이 기능을 웹 화면으로 옮긴 버전은 [week_streamlit](../week_streamlit/)에 있습니다.

## 문제 정의

패션 질문은 글만으로 답하기 어렵습니다. 근거가 될 자료가 **사진**인데, 일반 텍스트 RAG는 사진을 검색할 수 없습니다. 또 수업에서 쓴 CLIP 모델은 영어 위주로 학습돼 한국어 질문을 그대로 넣으면 검색이 잘 맞지 않습니다.

## 해결

- **텍스트로 사진 검색**: OpenCLIP이 글과 사진을 같은 벡터 공간에 놓기 때문에, Chroma에 사진을 저장하고 문장으로 검색합니다.
- **번역 체인**: 질문을 영어로 바꿔 검색하고, 답변은 다시 한국어로 바꿉니다.
- **비전 체인**: 가장 비슷한 사진 2장을 Base64로 바꿔 질문과 함께 `gpt-4o-mini`에 보냅니다.
- **필요한 만큼만 내려받기**: Fashionpedia를 `streaming=True`로 연결해 앞의 500장만 저장합니다. 이미 있으면 건너뜁니다.

## 설계도

```mermaid
flowchart LR
    F[("Fashionpedia<br/>스트리밍 500장")] --> CL["OpenCLIP<br/>이미지 임베딩"] --> DB[("Chroma<br/>fashion_images")]
    Q(["한국어 질문"]) --> T1["번역 체인<br/>→ 영어"]
    T1 --> S["CLIP 텍스트 임베딩<br/>유사 사진 검색"]
    DB --> S
    S -->|"상위 2장 · Base64"| V["비전 체인<br/>gpt-4o-mini"]
    T1 --> V
    V --> T2["번역 체인<br/>→ 한국어"] --> A(["사진 + 스타일링 조언"])
```

## 정량 성과

모두 `FashionRAG_멀티모달RAG_수업.ipynb`의 실행 출력입니다. 거리는 작을수록 비슷합니다.

| 항목 | 결과 |
|---|---|
| 저장한 이미지 | 500장 |
| "겨울에 입기 좋은 코트 스타일링 알려줘" | 1위 0.6948, 2위 0.7066 |
| "캐주얼한 데님 재킷 코디" | 1위 0.7036, 2위 0.7188 |
| "a black leather jacket" 4장 검색 | 0.6913 ~ 0.7117 |
| 노트북 실습 문제 | 4개 중 3개 작성 (사진으로 사진 찾기는 빈칸) |

> 검색 정확도를 정답과 비교해 재지는 않았습니다.

## 막혔던 곳과 남은 문제

| 위치 | 내용 | 고치는 법 |
|---|---|---|
| 실습 4 거리 필터 | 기준을 `1.5`로 뒀는데 실제 거리는 0.729~0.747이라 **5장이 모두 통과**, 걸러지는 사진이 없음 | 실제 거리 분포를 보고 기준을 낮추기 |
| 실습 2 사진으로 검색 | `ex2_results = ` 뒤가 비어 있어 실행하면 문법 오류 | `query_uris`로 검색하는 코드 작성 |
| 실습 3 페르소나 | system 프롬프트에 `Yor are` 오타 | `You are`로 수정 |
| 확인 퀴즈 7문제 | 답을 적지 않음 | 답 작성 |
| `FashionRAG_테스트.ipynb` | 다른 데이터셋으로 푸는 시험지. 아직 풀지 않았고 실행 기록도 없음 | 개념 10 · 코드 6 · 응용 2문제 풀기 |

## 기술 스택

Python, OpenCLIP, Chroma, LangChain(LCEL), OpenAI API(`gpt-4o-mini`), Hugging Face Datasets, Pillow, Jupyter Notebook

## 파일 구성

| 파일 | 내용 |
|---|---|
| `FashionRAG_멀티모달RAG_수업.ipynb` | 데이터 준비 → 벡터 DB → 체인 → 전체 파이프라인, 실습 문제 (출력 포함) |
| `FashionRAG_테스트.ipynb` | 상품 사진 데이터셋으로 다시 만들어 보는 시험지 (미작성) |
| `NOTES.md` | 수업 정리 |

## 실행 방법

```bash
pip install "chromadb==1.5.9" open-clip-torch pillow datasets langchain-core langchain-openai python-dotenv ipywidgets jupyter
```

이 폴더에 `.env` 파일을 만들고 키를 넣습니다. (`.env`는 커밋하지 않습니다)

```
OPENAI_API_KEY=YOUR_API_KEY
```

`jupyter notebook`으로 수업 노트북을 열어 위에서부터 실행합니다. 처음에는 CLIP 모델과 사진을 내려받아 시간이 걸리고, 질문할 때마다 OpenAI API 비용이 듭니다. 사진과 벡터 DB는 저장소에 포함하지 않았습니다.
