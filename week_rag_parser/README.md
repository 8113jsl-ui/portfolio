# RAG 문서 파서

> PDF 유형(텍스트/스캔)을 먼저 판별하고 Unstructured API로 파싱하는 전처리 실습

수업에서 배운 내용은 [NOTES.md](NOTES.md)에 있습니다.

## 문제 정의

RAG는 문서에서 글자를 제대로 꺼내는 데서 시작합니다. 그런데 PDF는 겉모습이 같아도 글자가 들어 있는 **텍스트 PDF**와 페이지가 통째로 이미지인 **스캔본**이 있습니다. 스캔본은 일반 추출로 글자가 0자 나오기 때문에, 파싱 방법을 정하기 전에 유형부터 확인해야 합니다.

## 해결

- **유형 판별**: PyMuPDF로 앞 3쪽의 글자 수를 더해 50자 미만이면 스캔본, 아니면 텍스트 PDF로 봅니다. (`check_pdf_type.py`)
- **테스트용 스캔본**: PDF의 각 페이지를 150 DPI 이미지로 바꿔 새 PDF에 붙이면 글자 정보가 사라진 파일이 됩니다. (`make_scan.py`)
- **파싱**: `UnstructuredLoader`에 `partition_via_api=True`를 줘서 서버에서 처리합니다. `strategy="hi_res"`로 레이아웃을 인식하고, `chunking_strategy="by_title"`로 제목 단위 최대 1,000자 조각을 만듭니다. (`main.py`)
- **키 관리**: API 키와 주소는 `.env`에서 읽고, 점검할 때는 키의 앞 4자리만 출력합니다. (`test_key.py`)

## 설계도

```mermaid
flowchart LR
    T["sample_text.pdf"] --> MS["make_scan.py<br/>150 DPI 이미지로 변환"] --> S["sample_scan.pdf"]
    T & S & TB["sample_table.pdf"] --> CK{"check_pdf_type.py<br/>앞 3쪽 글자 수 50자 미만?"}
    CK -- 예 --> SC(["스캔본<br/>OCR 필요"])
    CK -- 아니오 --> TX(["텍스트 PDF"])
    ENV[(".env<br/>API 키 · 주소")] --> M
    TB --> M["main.py<br/>UnstructuredLoader<br/>hi_res · by_title"]
    M --> D(["Document 조각<br/>앞 3개 미리보기"])
```

판별과 파싱은 서로 다른 스크립트입니다. 판별 결과에 따라 전략을 자동으로 고르는 기능은 아직 없습니다.

## 정량 성과

`check_pdf_type.py`를 실행한 결과입니다.

| 파일 | 추출 글자 수 | 판별 |
|---|---|---|
| `sample_table.pdf` | 1,247자 | 텍스트 PDF |
| `sample_scan.pdf` | 0자 | 스캔본 (OCR 필요) |
| `sample_text.pdf` | 0자 | 스캔본 (OCR 필요) |

> `sample_text.pdf`는 이름과 달리 페이지가 이미지 한 장으로 된 PDF라서 스캔본으로 나왔습니다. 파일 이름이 아니라 **실제 글자 수로 확인해야 하는 이유**를 보여 주는 결과입니다. "텍스트 PDF를 스캔본으로 바꾸는" 비교를 제대로 하려면 글자가 들어 있는 PDF로 바꿔야 합니다.

`main.py`는 실행 출력이 남아 있지 않아 조각 수를 적지 않았습니다.

## 기술 스택

Python, PyMuPDF, LangChain(`langchain-unstructured`), Unstructured API, python-dotenv

## 파일 구성

| 파일 | 내용 |
|---|---|
| `check_pdf_type.py` | PDF 유형 판별 |
| `make_scan.py` | PDF를 이미지로 바꿔 스캔본 만들기 |
| `main.py` | `UnstructuredLoader`로 PDF 파싱, 앞 3개 조각 출력 |
| `test_key.py` | `.env`의 API 키 로딩 점검 |
| `NOTES.md` | 수업 정리 |

## 실행 방법

```bash
pip install pymupdf langchain-unstructured python-dotenv
```

이 폴더에 `.env` 파일을 만듭니다. (`.env`는 커밋하지 않습니다)

```
UNSTRUCTURED_API_KEY=YOUR_API_KEY
UNSTRUCTURED_API_URL=YOUR_API_URL
```

`data/` 폴더에 `sample_text.pdf`와 `sample_table.pdf`를 넣고 순서대로 실행합니다. (PDF는 저장소에 포함하지 않았습니다)

```bash
python make_scan.py        # sample_scan.pdf 생성
python check_pdf_type.py   # 유형 판별
python test_key.py         # API 키 확인
python main.py             # 파싱 (Unstructured API 사용)
```
