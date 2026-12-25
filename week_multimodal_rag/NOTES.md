# 수업 정리: 멀티모달 RAG (11/4 ~ 11/6)

수업 녹음을 다시 들으며 정리한 노트입니다. 코드로 직접 확인한 내용과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 한눈에 보기

| 날짜 | 배운 것 |
|---|---|
| 11/4(수) 오후 | 데이터 추출: `partition_pdf` 옵션, 요소 분류, 상대/절대 경로와 `pathlib`, tiktoken 2차 분할, 요소 집계, 이미지 추출 |
| 11/5(목) | 요약 생성: pickle 복원, 키 검증, LCEL 요약 체인과 `batch`, 압축률, Base64 이미지 요약(VLM), 요약 품질 검증 |
| 11/6(금) | 개념 확인 45문항 해설, MultiVectorRetriever(요약은 Chroma, 원본은 docstore), Base64 판별, 멀티모달 체인, 텍스트 전용 RAG와 비교 미션 |

전체 흐름은 **추출 → 청킹 → 요약하며 저장 → 체인 → 답변**이에요. 파서 개념과 Unstructured API 실습은 [week_rag_parser/NOTES.md](../week_rag_parser/NOTES.md)에 있어요.

## 11/4: PDF에서 텍스트·표·이미지 꺼내기

→ [practice/01_데이터추출__연습본.ipynb](practice/01_데이터추출__연습본.ipynb), [src/extract.py](src/extract.py)

### 프로젝트 준비
- 가상환경은 Git에 올릴 필요가 없고, `.env`는 올리면 큰일 나요. 대신 키를 뺀 `.env.example`을 올려요.
- 문제가 생기면 이슈에 다 적어 두라고 했어요. 트러블슈팅 기록이 자기 자산이 된다는 이유였어요.
- 최신 Unstructured가 Python 3.12 기준이라 3.11 커널과 버전이 안 맞는 문제가 있었어요. **내 커널 버전에 맞춰** 라이브러리를 설치해야 해요.
- requirements의 패키지마다 왜 필요한지 조사해 보라고 했어요. "주더라도 무엇에 쓰는 물건인지는 알고 써야 한다."

### 추출 함수와 분류
- `extract_pdf_elements(path, fname)`에서 `partition_pdf`에 이미지 추출, `infer_table_structure`(표 구조 추론), `chunking_strategy="by_title"`, `max_characters` 같은 옵션을 줘요. 표 옵션을 빼먹으면 표 결과가 빈 리스트로 나와요.
- 파라미터 이름은 내가 정하는 게 아니라 함수에 정의된 것이고 나는 값만 넣어요. 이게 표준화된 인터페이스라는 설명이 있었어요.
- `categorize_elements(...)`는 요소 리스트를 받아 표와 텍스트로 나눠요.

### 경로 다루기
- `os.getcwd()`, `os.path.join`, 그리고 `pathlib.Path`의 `parent`·`name`·`resolve()`·`exists()`를 배웠어요.
- 상대 경로는 나를 기준으로(`.` 현재, `..` 한 단계 위), 절대 경로는 루트를 기준으로 찾아가요. **서버는 절대 경로를 쓰지 않고 상대 경로를 쓴다**고 했어요.
- 같은 레벨에 있는 폴더·파일은 모두 "형제"라는 식으로 디렉터리 구조를 읽는 연습을 했어요.

### 2차 분할과 집계
- `CharacterTextSplitter.from_tiktoken_encoder(chunk_size=2000, chunk_overlap=200)`로 토큰 기준으로 다시 잘라요.
- 멀티모달은 **어떤 타입의 요소가 몇 개 나왔는지 반드시 집계**해야 해요. `collections.Counter`로 셌어요.
- 표가 0개로 나올 수도 있어요. PDF 안의 표가 **그림으로 그려져 있으면** 테이블로 안 잡혀요.
- 추출된 이미지는 PDF 옆 `figures` 폴더에 저장돼요.
- 하루 정리 발표에서 "auto·fast는 텍스트만, 이미지·표가 필요하면 hi_res"로 정리됐어요.

## 11/5: 요약 만들기

→ [practice/02_요약생성_학습_(주석만).ipynb](practice/02_요약생성_학습_(주석만).ipynb), [src/summarize.py](src/summarize.py)

### 시작 전 준비
- `hi_res` 추출은 몇 분씩 걸리고 이미지는 비용도 커서, **한 번 돌린 결과는 pickle로 저장해 재사용**해요. "냉동 보관했다가 해동해서 쓰는 도구"라는 비유였어요.
- 피클은 바이너리라 `open(..., "rb")`로 열고, dump할 때 쓴 **키 이름과 똑같이** 꺼내야 해요.
- 프로젝트 루트를 자동으로 잡고(현재 폴더가 `practice`면 부모를 루트로), 루트의 `.env`를 읽어요.
- 키가 없으면 `raise ValueError(...)`로 사람이 이해할 수 있는 메시지를 띄우고, `models.list()`를 한 번 호출해서 키가 **실제로 유효한지**까지 확인해요. 예외 처리는 원인을 출력하고 안전하게 멈추기 위한 것이에요.

### 텍스트·표 요약 체인
- 요약 체인은 컨베이어 벨트처럼 입력 포장 → 프롬프트 → 모델 → 파서로 흘러가요. 순서는 반드시 `prompt | model | parser`예요(수업 화면에서 순서가 뒤바뀐 걸 찾아내는 일도 있었어요).
- `invoke`는 한 건, `batch`는 여러 건을 동시에 처리해요. `{"max_concurrency": 5}`처럼 동시 요청 수를 제한하고, 너무 높이면 rate limit 에러가 반드시 나요.
- 프롬프트는 "검색용 요약"이라는 목적을 분명히 적고, `ChatOpenAI(model="gpt-4o-mini", temperature=0)`으로 일관되게 만들어요.
- `time.time()`으로 소요 시간을 재 봤어요.

### 압축률로 품질 보기
- 원본과 요약을 나란히 출력하고 **압축률(요약 ÷ 원본)**을 봐요. 검색용 요약은 5~20%가 적당하고, 30% 이상이면 덜 줄인 것, 3% 미만이면 너무 짧은 것이에요.
- 그래도 숫자보다 **요약을 직접 읽고 핵심 키워드가 담겼는지** 보는 게 더 중요하고, 진짜 기준은 "실제 질문으로 검색이 잘 되는가"라고 했어요.

### 이미지 요약 (Base64 + VLM)
- API는 문자열만 주고받을 수 있어서 이미지를 그냥 못 넘겨요. **Base64로 글자로 바꿔서** 보내요. 호환성, 전송 안전성, 손상 방지가 이유예요.
- `encode_image`는 이미지를 `"rb"`로 읽어 `base64.b64encode(...).decode("utf-8")`로 문자열을 만들어요.
- 하나의 `HumanMessage` content에 **텍스트 조각과 이미지 조각을 리스트로** 함께 넣고, 이미지는 `data:image/jpeg;base64,...` 형태의 data URL로 넘겨요. 괄호가 어디서 닫히는지 헷갈리기 쉬워요.
- 이미지가 깨지거나 크기 한도를 넘으면 대부분 **400 오류**로 와요. 그래서 압축·인코딩 검증 로직이 필요해요.
- 지시문은 **영어로 쓰고 결과만 한국어로** 받는 게 좋다고 했어요. 영어/한국어 지시문 두 버전을 비교하는 과제도 있었어요.
- 이미지 요약에는 그래프 이름·축·단위가 들어가야 검색이 돼요. `zip(image_files, image_summaries)`로 그림과 요약을 같이 띄워서 검증했어요.
- 마지막에 요약도 pickle로 저장하고, pickle과 그림은 `.gitignore`에 넣어요.

## 11/6: 요약으로 찾고 원본으로 답하기

→ [practice/03_임베딩_최종체인_연습.ipynb](practice/03_임베딩_최종체인_연습.ipynb), [src/retriever.py](src/retriever.py)

### 개념 확인 문제
- 3일치 내용으로 45문항을 풀고 해설을 들었어요. 핵심은 **"검색에는 요약, 답변 생성에는 원본"**이에요.
- 환경 쪽으로는 설치 후 명령을 못 찾으면 터미널을 완전히 껐다 켜거나 PATH를 확인하기, 최신보다 안정화된 LTS 버전 쓰기가 정리됐어요.

### MultiVectorRetriever
- 구조는 "도서관 검색대"예요. 요약(색인 카드)으로 위치를 찾고 서가에서 원본(책)을 꺼내요.
  - `MultiVectorRetriever` = 검색대 (LangChain 1.x에서는 `langchain_classic`에서 import)
  - `Chroma` + `OpenAIEmbeddings(model="text-embedding-3-small")` = 요약 임베딩과 검색
  - `InMemoryStore` = 원본 보관. 노트북을 끄면 사라지니 운영에서는 Redis·DB 같은 영속 저장소가 필요해요
- 원본마다 `str(uuid.uuid4())`로 **doc_id**를 발급해요. 요약은 `Document(page_content=요약, metadata={"doc_id": id})`로 만들어 `retriever.vectorstore.add_documents(...)`에, 원본은 `retriever.docstore.mset(list(zip(doc_ids, 원본)))`에 넣어요.
- 저장 셀은 **한 번만** 실행해야 해요. 여러 번 돌리면 데이터가 중복으로 쌓여요.
- **요약 수와 원본 수가 같은지 항상 확인**하라고 했어요.
- 리트리버가 실제로 뒤지는 대상은 원본이 아니라 **벡터스토어 안의 요약 임베딩**이에요. Base64 이미지는 검색 대상이 될 수 없어서, 이미지 요약 품질이 곧 검색 품질이에요.
- 검색 테스트 질문은 자기 PDF의 표·그래프를 보고 만들어야 의미가 있어요.

### 이미지/텍스트 나누기와 최종 체인
- 검색된 원본에서 Base64 이미지를 정규식으로 골라내고, `split_image_text_types(docs)`로 이미지와 텍스트를 나눠요. 이미지 Base64는 보통 수만~수십만 자, 텍스트 청크는 천 자 안팎이라 길이 차이도 커요.
- `img_prompt_func`는 모델이 그림을 먼저 보도록 **이미지를 먼저** 넣고, 그다음 텍스트 근거와 질문을 넣어요.
- `{"context": retriever | ..., "question": RunnablePassthrough()} | 프롬프트 함수 | model | parser`로 체인을 조립해요. 파이프라인 조립은 실무에서 직접 하게 될 부분이라고 했어요.
- 팀 미션으로 이미지를 뺀 **텍스트 전용 RAG**를 같은 문서·프롬프트·질문으로 만들어 Before/After를 비교했어요. → 결과 기록은 [README.md](README.md)와 [STUDY.md](STUDY.md)
- 과제는 노트북을 `src/` 아래 파이썬 파일 3개로 나눠 구조화하고 GitHub에 올리는 것이었어요. → [src/](src/), 통합본 [notebooks/Multi_modal_RAG.ipynb](notebooks/Multi_modal_RAG.ipynb)

## 기억해 둘 말
- "검색에는 요약, 답변 생성에는 원본을 사용한다."
- "압축률의 기준은 실제 질문으로 검색이 잘 되는지여야 한다."
- "구조를 명확히 파악하지 못한 상태에서 계속 바이브하면 주체성을 잃는다."
