# 멀티모달 RAG

> PDF의 텍스트·표·이미지를 분리해 요약하고, 다중 벡터 검색으로 그래프·표 내용까지 답하는 RAG

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 문제 정의

사용한 자료는 「경제상황 평가(2026.10월)」 보도자료(PDF, 21쪽)입니다. 핵심 수치가 **본문 문장이 아니라 그래프 이미지 안에** 들어 있습니다.
텍스트만 임베딩하는 일반 RAG는 "24년말 대비 26년 1분기의 누적 평가이익"처럼 그래프에서 읽어야 하는 질문에 **"자료에 없습니다"** 라고 답합니다.

## 해결

- `unstructured`의 `partition_pdf(strategy="hi_res")`로 PDF를 **텍스트 18청크 · 표 5건 · 이미지 41장**으로 분리했습니다.
- 텍스트·표는 `gpt-4o-mini`로, 이미지는 Base64로 바꿔 `gpt-4o-mini` 비전 입력으로 **검색용 요약문**을 만들었습니다. (이미지는 영어 지시 + 한국어 출력)
- `MultiVectorRetriever`로 **요약은 Chroma, 원본은 docstore**에 같은 `doc_id`로 저장했습니다. 요약으로 검색하고, 답변에는 **원본 이미지·표**를 넘깁니다.
- 최종 체인은 검색된 원본을 이미지/텍스트로 나눠 **이미지 먼저 + 텍스트 + 질문** 순서로 멀티모달 LLM에 전달합니다.
- 추출·요약 결과는 `extracted.pkl`, `summaries.pkl`로 저장해 다시 실행할 때 API 비용과 시간을 아꼈습니다.

## 설계도

```mermaid
flowchart LR
    PDF(["PDF<br/>경제상황 평가 21쪽"])

    subgraph S1["① 추출 · src/extract.py"]
        EX["partition_pdf<br/>hi_res · by_title"]
        T["텍스트 18청크"]
        TB["표 5건"]
        IMG["이미지 41장"]
    end

    subgraph S2["② 요약 · src/summarize.py"]
        TS["텍스트·표 요약<br/>gpt-4o-mini"]
        IS["이미지 요약<br/>gpt-4o-mini 비전"]
    end

    subgraph S3["③ 검색·답변 · src/retriever.py"]
        VS[("Chroma<br/>요약 임베딩")]
        DS[("InMemoryStore<br/>원본")]
        RT{{"MultiVectorRetriever<br/>k=4"}}
        LLM["gpt-4o-mini<br/>이미지 + 텍스트 입력"]
    end

    Q(["질문"])
    A(["답변"])

    PDF --> EX --> T & TB & IMG
    T & TB --> TS
    IMG --> IS
    TS & IS -- "요약만 임베딩" --> VS
    T & TB & IMG -. "원본 (같은 doc_id)" .-> DS
    Q --> RT
    VS -- "요약으로 검색" --> RT
    RT -- "doc_id로 원본 조회" --> DS
    DS -- "원본 이미지·텍스트" --> LLM
    Q --> LLM --> A
```

## 정량 성과

| 항목 | 결과 |
|---|---|
| 추출 | 요소 17개 → 텍스트 12블록(→ **18청크**), 표 **5건**, 이미지 **41장** |
| 색인 | 요약 **64건** (텍스트 18 + 표 5 + 이미지 41) |
| 텍스트 요약 토큰 (tiktoken 추정) | 입력 13,512 / 출력 4,851 / 합계 18,363 |
| 요약 시간 | 텍스트·표 30.0초, 이미지 41장 83.3초 |
| Before / After | 텍스트 전용 RAG **"답변 불가"** → 멀티모달 RAG **"571조 원"** (같은 질문, 같은 모델 `gpt-4o-mini`, k=4) |
| 답변 생성 시간 | 2.9초 (멀티모달 체인 1회) |
| 질의응답 | 5건 기록 (근거 원본의 이미지/텍스트 건수 포함) → [STUDY.md](STUDY.md#3-실험-결과-기록) |
| 스스로 찾은 실수 | 13건 → [STUDY.md](STUDY.md#2-막혔던-곳과-실수) |

> `practice/03`에서는 같은 질문에 948조 원으로 잘못 답했습니다. 검색된 원본 4건은 두 실행이 같았고, 모델이 같은 그래프에서 바로 옆 분기(26.2/4) 값을 읽은 것입니다. 원본 그래프의 26.1/4 값은 571조 원이 맞습니다. 검색이 맞아도 그래프 수치 읽기는 틀릴 수 있습니다.

## 기술 스택

Python 3.11, LangChain (LCEL, `langchain_classic` MultiVectorRetriever), Unstructured (`hi_res`, Poppler·Tesseract), OpenAI `gpt-4o-mini`(텍스트·비전) · `text-embedding-3-small`, Chroma, tiktoken, Jupyter Notebook

## 파일 구성

| 파일 | 내용 |
|---|---|
| `settings.py` | 가상환경·Poppler·Tesseract·패키지 설치 점검 |
| `src/extract.py` | ① PDF 텍스트·표·이미지 추출, 토큰 분할, `extracted.pkl` 저장 |
| `src/summarize.py` | ② 텍스트·표·이미지 요약, 토큰 측정, `summaries.pkl` 저장 |
| `src/retriever.py` | ③ 다중 벡터 검색기, 멀티모달 체인, Before/After, 질의응답 5건 |
| `notebooks/Multi_modal_RAG.ipynb` | 전체 파이프라인 통합 노트북 (출력 포함) |
| `practice/01_데이터추출__연습본.ipynb` | 추출 빈칸 연습 |
| `practice/01_데이터추출_모닝학습_시험지.ipynb` | 추출 코드를 주석만 보고 다시 작성 |
| `practice/02_요약생성__연습본.ipynb` | 요약 빈칸 연습본 (미실행) |
| `practice/02_요약생성_학습_(주석만).ipynb` | 요약 단계 코드 작성 |
| `practice/03_임베딩_최종체인_연습.ipynb` | 검색기·최종 체인·Before/After |
| `STUDY.md` | 학습 노트: 배운 개념, 실수와 원인, 실험 결과 |

## 실행 방법

```bash
pip install "langchain>=1.0" "langchain-classic>=1.0" langchain-openai langchain-chroma \
            "unstructured[all-docs]" chromadb tiktoken pillow python-dotenv jupyter
```

PDF 표·이미지 추출(`hi_res`)에는 **Poppler**와 **Tesseract**가 OS에 설치되어 있어야 합니다. `python settings.py`로 설치 여부를 확인할 수 있습니다.

이 폴더에서 `.env` 파일을 만들고 키를 넣습니다. (`.env`는 커밋하지 않습니다)

```
OPENAI_API_KEY=YOUR_API_KEY
```

분석할 PDF를 `data/invest.pdf`에 넣은 뒤, 이 폴더에서 순서대로 실행합니다. (PDF와 추출 결과는 저장소에 포함하지 않았습니다)

```bash
python src/extract.py      # ① → data/figures/, data/processed/extracted.pkl
python src/summarize.py    # ② → data/processed/summaries.pkl  (API 비용 발생)
python src/retriever.py    # ③ 검색·답변, Before/After, 질의 5건  (API 비용 발생)
```
