# LLM 챗봇 · LCEL 체인

> LangChain LCEL로 LLM 처리 흐름을 체인으로 구성한 실습과 CLI 페르소나 챗봇

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 문제 정의

해외 고객 문의 이메일을 처리하려면 번역, 요약, 긴급도 판단, 언어 확인, 답장 작성, 답장 검토용 번역을 차례로 해야 합니다. 이걸 LLM 호출 6번으로 따로 짜면 앞 단계 결과를 다음 단계에 넘기는 코드가 흩어집니다.
또 같은 질문이라도 듣는 사람(분석가, 마케터 등)에 따라 다른 관점의 답이 필요한데, 역할마다 챗봇을 따로 만들면 코드가 중복됩니다.

## 해결

- 각 단계를 `프롬프트 | LLM | StrOutputParser()` 체인으로 만들고, `RunnablePassthrough.assign`으로 이어 **결과가 한 딕셔너리에 누적**되게 했습니다. (Issue #3 긴급도·언어 식별, #4 답변 생성·번역, #5 전체 결합)
- 언어 식별에는 번역본이 아닌 **원본 이메일**을 넣고, 긴급도는 "숫자만 대답"하도록 출력 형식을 좁혔습니다.
- 챗봇은 체인 하나(`ChatPromptTemplate` system `{role}` + `gpt-4o-mini`)에 **system 메시지만 바꿔 넣어** 페르소나 5개를 지원했습니다.
- 입력이 `/`로 시작하면 명령어(`/change`, `/persona`, `/help`, `/quit`)로 처리하고, `(페르소나, 종료여부)` 튜플을 돌려줘 상태를 이어받게 했습니다.

## 설계도

### CS 이메일 순차 체인 (`sequential_chain_02_practice.py`)

```mermaid
flowchart LR
    IN(["inquiry<br/>원본 이메일"]) --> T["① 번역<br/>translation"]
    T --> S["② 요약<br/>summary"]
    T --> U["③ 긴급도 0~10<br/>urgency_score"]
    IN --> L["④ 언어 식별<br/>language"]
    S --> R1["⑤ 원본 언어로 답변<br/>reply1"]
    L --> R1
    R1 --> R2["⑥ 답변 한국어 번역<br/>reply2"]
    R2 --> OUT(["결과 딕셔너리<br/>키 7개"])

    subgraph A1["assign 1단계"]
        T
    end
    subgraph A2["assign 2단계 (키 3개 한 번에)"]
        S
        U
        L
    end
```

### CLI 페르소나 챗봇 (`[시험]CLI_페르소나_챗봇.ipynb`)

```mermaid
flowchart TD
    Q(["사용자 입력"]) --> C{"'/'로 시작?"}
    C -- 예 --> H["handle_command()<br/>/change · /persona · /help · /quit"]
    H --> P[("현재 페르소나")]
    C -- 아니오 --> ASK["ask(페르소나, 질문)"]
    P --> ASK
    D[("PERSONAS<br/>5개 system 메시지")] --> ASK
    ASK --> CH["ChatPromptTemplate<br/>system: {role} · human: {question}<br/>| gpt-4o-mini"]
    CH --> A(["답변 .content"])
```

## 정량 성과

| 항목 | 결과 |
|---|---|
| CS 이메일 체인 | 6단계, 결과 키 7개 (`inquiry`~`reply2`). 이 파일에 구현된 부분: Issue #3·#4·#5 (체인 함수 4개 + 결합 함수) |
| 페르소나 | 5개 등록 (분석가, 마케터, 개발자, 기획자, 디자이너) |
| 페르소나 비교 | 같은 질문에 분석가 5개 항목, 마케터 6개 항목 + 사례 절로 답변 구조가 달라짐 |
| 명령어 테스트 | 5회 호출 모두 기능 동작 (출력 형식 차이 2곳) |
| 평가 과제 | 13문제 중 11문제 작성·실행, 대화 루프(문제 12·13) 미완성 |
| 스스로 찾은 실수 | 9건 → [STUDY.md](STUDY.md#2-막혔던-곳과-실수) |

> CS 이메일 체인은 실행 출력이 남아 있지 않아 응답 결과는 적지 않았습니다.
>
> 알려진 문제: 챗봇의 `ask()`는 매개변수 이름 오타(`quetion`) 때문에 넘겨준 질문 대신 전역 변수 `question`에 답합니다. 원인과 고치는 법은 [STUDY.md](STUDY.md#2-막혔던-곳과-실수)에 적었습니다.

## 기술 스택

Python, LangChain(LCEL, `langchain-core`, `langchain-openai`), OpenAI API(`gpt-4o-mini`), python-dotenv, Jupyter Notebook

## 파일 구성

| 파일 | 내용 |
|---|---|
| `sequential_chain_02_practice.py` | LCEL 순차 체인으로 해외 고객 문의 이메일 자동 처리 (6인 협업 스켈레톤, Issue #3·#4·#5 구현 포함) |
| `LCEL 숙박 시설 리뷰.py` | 숙박 시설 리뷰 분석 실습 저장소 링크 (코드 없음) |
| `[시험]CLI_페르소나_챗봇.ipynb` | CLI 페르소나 챗봇 (평가 과제) |
| `STUDY.md` | 학습 노트: 배운 개념, 실수와 원인, 실험 결과 |

## 실행 방법

```bash
pip install langchain langchain-openai python-dotenv jupyter
```

프로젝트 폴더에 `.env` 파일을 만들고 키를 넣습니다.

```
OPENAI_API_KEY=YOUR_API_KEY
```

노트북은 Jupyter에서 위에서부터 순서대로 실행합니다.

```bash
jupyter notebook
```

`sequential_chain_02_practice.py`는 협업 스켈레톤이라 Issue #1(LLM·입력 데이터), #2(번역·요약 체인), #6(`main`)이 채워져야 실행됩니다. 그대로 실행하면 `NotImplementedError`가 납니다.

```bash
python sequential_chain_02_practice.py
```
