# 다형성

> 공통 인터페이스와 오버라이딩으로 if-elif 분기 없이 여러 객체를 처리

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 문제 정의

결제 수단·상품 종류·AI 서비스를 `if / elif`로 나누면, 종류가 하나 늘 때마다 **분기가 있는 모든 함수**를 찾아 고쳐야 합니다.
(쇼핑몰 예제에서는 "도서" 하나를 추가하려고 `calc_price`, `shipping_info` 두 함수를 모두 고쳐야 했습니다.)
또 자식 클래스가 필요한 메서드를 깜빡해도 에러 없이 부모 기본값이 실행되는 **조용한 버그**가 생깁니다.

## 해결

- 부모 클래스(`Payment`, `Product`, `Animal`)에 **공통 메서드 이름**을 정하고, 자식은 다른 부분만 **오버라이딩**했습니다.
- 사용하는 쪽은 종류를 묻지 않고 `for p in payments: p.fee()`처럼 **같은 명령 하나**로 처리합니다.
- 구현 누락은 `NotImplementedError`(호출 시점) → `@abstractmethod`(객체 생성 시점) 순서로 더 일찍 잡도록 바꿨습니다.
- 상속 관계가 없는 객체도 같은 메서드 이름만 있으면 함께 처리하는 **덕 타이핑**과, 메서드 유무를 먼저 확인하는 `hasattr()`을 썼습니다.
- 정사각형·직사각형 예제로 "부모 자리에 자식을 넣어도 결과가 같아야 한다"는 **LSP**를 확인했습니다.

## 설계도

끝까지 풀어 통과한 결제 수단 정산 실습의 구조입니다.

```mermaid
classDiagram
    class Payment {
        <<abstract>>
        amount
        fee()* int
        approve_message()* str
        settle_amount() int
    }
    class CardPayment {
        fee() 2.5%
        approve_message()
    }
    class EasyPayment {
        fee() 1.8%
        approve_message()
    }
    class BankTransfer {
        fee() 500원
        approve_message()
    }
    class PointPayment {
        fee() 0원
        approve_message()
    }
    Payment <|-- CardPayment
    Payment <|-- EasyPayment
    Payment <|-- BankTransfer
    Payment <|-- PointPayment
    note for Payment "settle_amount() = amount - fee()\n부모에 한 번만 작성"
```

`settle(payments)`는 결제 수단을 묻지 않고 `fee()`와 `settle_amount()`만 불러 합계를 냅니다.

## 정량 성과

| 항목 | 결과 |
|---|---|
| 새 결제 수단 추가 시 수정량 | **반복문 0줄**, 클래스 1개 + 리스트 1줄 (확인 셀 메시지 그대로) |
| 결제 수단 정산 | 문제 1~4 확인 셀 모두 통과, 도전 문제(추상 클래스)까지 작성 |
| if-elif → 클래스 리팩터링 | 쇼핑몰 3종 상품 합계 `1,359,200원`으로 리팩터링 전후 동일 |
| LSP 예제 | 직사각형 `20` vs 정사각형 `16`으로 치환이 깨지는 것 확인 |
| 진행률 | 노트북 4개 중 2개 완료, 2개는 일부 실습 미완 → [STUDY.md](STUDY.md#4-다음에-할-것) |
| 스스로 찾은 문제점 | 4건 → [STUDY.md](STUDY.md#2-막혔던-곳과-실수) |

## 기술 스택

Python 3.11 (`abc` 모듈), Jupyter Notebook

## 파일 구성

| 파일 | 내용 |
|---|---|
| `9_다형성_실습.ipynb` | 오버라이딩, `NotImplementedError`, `abc`, 덕 타이핑, `hasattr`, `__str__` |
| `다형성_제품도메인.ipynb` | 쇼핑몰 가격·배송 규칙을 `Product` 계층으로 리팩터링 |
| `실습_결제수단정산.ipynb` | 결제 수단 정산 시스템 리팩터링 (문제 1~4 + 도전 문제) |
| `AreaCalculator.py` / `.ipynb` | 정사각형·직사각형 LSP 위반과 개선 |
| `STUDY.md` | 학습 노트: 배운 개념, 실수와 원인, 퀴즈 기록 |

## 실행 방법

```bash
python AreaCalculator.py
```

노트북은 `jupyter notebook`으로 열어 위에서부터 순서대로 실행합니다.
