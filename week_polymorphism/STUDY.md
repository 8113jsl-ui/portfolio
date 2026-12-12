# 스터디 노트: 다형성

`if / elif`로 종류를 나누던 코드를 "같은 이름의 메서드를 가진 여러 클래스"로 바꾸는 연습을 했습니다.
노트북 4개의 코드, 내가 적은 주석·📌 답, 실행 출력을 근거로 정리했습니다. **아직 풀지 않은 실습도 그대로 적었습니다.**

| 순서 | 파일 | 한 일 | 진행 |
|---|---|---|---|
| 1 | [9_다형성_실습.ipynb](9_다형성_실습.ipynb) | if-elif의 한계, 오버라이딩 다형성, `NotImplementedError`, `abc` 추상 클래스, 덕 타이핑, `hasattr`, `__str__` | 개념 셀 9개 완료 · 실습 1~3, 퀴즈 미완 |
| 2 | [다형성_제품도메인.ipynb](다형성_제품도메인.ipynb) | 쇼핑몰 가격·배송 규칙을 `Product` 계층으로 리팩터링 | 실습 1-1 완료 · 2-1 이후 미완 |
| 3 | [실습_결제수단정산.ipynb](실습_결제수단정산.ipynb) | 결제 수단별 수수료 계산을 `Payment` 계층으로 리팩터링, 추상 클래스로 구현 누락 막기 | 문제 1~4 통과 + 도전 문제 |
| 4 | [AreaCalculator.py](AreaCalculator.py) | 정사각형·직사각형 예제로 LSP(리스코프 치환 원칙) 위반과 개선 확인 | 실행 확인 |

## 1. 배운 개념

### if-elif의 한계
- 서비스별로 `elif`를 나누는 `ask_ai()`에 `llama`를 직접 추가해 봤습니다.
  - 내 답: "새 모델을 추가하려면 elif 구문을 하나 더 추가해야 한다", "모델이 20개가 되면 elif 구문 × 16개 = 32줄을 더 추가해야 한다"
- 쇼핑몰 예제에서도 `calc_price`, `shipping_info` **두 함수 모두에** "도서" 분기를 넣어야 확인 셀이 통과했습니다. 종류가 하나 늘 때 고칠 곳이 함수 수만큼 늘어납니다.

### 오버라이딩 다형성: "하나의 명령, 여러 결과"
- `Dog`, `Cat`, `Cow`가 같은 이름의 `speak()`를 가지면, `for a in animals: a.speak()` 한 줄로 각자 다른 소리가 납니다.
- `Duck`을 추가하고 리스트에 `append`만 했더니 **for 문을 고치지 않아도** `북경오리: 꽥꽥!`이 나왔습니다.
- `Product` 계층에서 `item.final_price()`가 노트북 `1,260,000` / 후드티 `71,200` / 감귤박스 `28,000`으로 다르게 계산되어, if-elif 버전과 합계(`1,359,200원`)가 같았습니다.
  - 내 주석: "레거시 코드 → 다형성 코드로 바꾸는 게 우리의 목표", "클래스 이름을 Type으로 보면 된다"
  - `Clothing`은 `shipping_info`를 쓰지 않아도 됩니다. 내 주석: "없어도 됨 (부모 클래스 메서드를 그대로 갖다 쓰면 되니까)"

### 구현을 깜빡했을 때 알려 주는 3단계
| 방법 | 언제 알 수 있나 | 직접 확인한 것 |
|---|---|---|
| 부모에 기본 구현 | 알 수 없음 (조용한 버그) | `Fish(Animal)`에 `speak()`를 안 만들면 부모 것이 그대로 실행됨. 내 답: "에러도 경고도 없이 부모의 메서드를 실행했다" |
| `raise NotImplementedError` | **호출하는 순간** | `Payment.fee()`를 구현 안 한 자식은 정산할 때 에러 |
| `@abstractmethod` (`abc`) | **객체를 만드는 순간** | `Broken("미완성")` → `Can't instantiate abstract class Broken with abstract method area`, `GiftCardPaymentABC(10_000)` → `... with abstract method fee` |

### 덕 타이핑
- 상속 관계가 없는 `Duck`, `Robot`, `Piano`도 `sound()`라는 같은 이름만 있으면 for 문 하나로 처리됩니다.
  - 내 답: "부모가 다르고/상속관계가 없어도, 메서드 이름만 같으면 메서드를 실행한다"
- 메서드가 없는 `Rock`이 섞이면 `AttributeError`가 나므로, `hasattr(t, "sound")`로 먼저 확인해 `Rock: 소리를 낼 수 없어요`를 출력했습니다.

### `__str__`
- `print(Dog("초코"))`는 `<__main__.Dog object at 0x...>`, `__str__`을 만든 `Cat`은 `🐱 사랑스러운 고양이 나비 냐옹~`이 나옵니다. `print`가 부르는 메서드를 오버라이딩한 것입니다.

### 결제 수단 정산 리팩터링 (끝까지 푼 실습)
- 부모 `Payment`에 `settle_amount() = amount - fee()`를 **한 번만** 두고, 자식 3개는 `fee()`와 `approve_message()`만 오버라이딩했습니다. (카드 2.5%, 간편결제 1.8%, 계좌이체 500원)
- `settle()`은 결제 수단을 묻지 않고 `sum(p.fee() for p in payments)`로 합칩니다. → `총 수수료: 3,900원 / 총 정산 금액: 346,100원`
- 문제 4에서 `PointPayment`를 추가할 때 **반복문은 0줄 수정**했습니다. → `문제 4 통과! 수정한 곳: 클래스 1개 추가 + 리스트 1줄 추가`

### LSP: "정사각형은 직사각형이다"가 코드에서는 깨진다
- `Square(Rectangle)`가 정사각형을 유지하려고 `set_width`를 바꾸면, `가로 5, 세로 4`로 바꾼 뒤 넓이를 기대한 쪽은 `20` 대신 `16`을 받습니다. (`Rectangle: 20`, `Square: 16`)
- 공통 부모는 "넓이를 가진다"(`Shape.area()`)까지만 약속하고, 자식이 부모 자리에 들어가도 **반환 타입(숫자)이 같아야** 대체할 수 있습니다. (`AreaCalculator -> 36`, `VolumeCalculator -> 72`)

## 2. 막혔던 곳과 실수

| 파일 | 증상 (출력) | 원인 | 고치는 법 |
|---|---|---|---|
| 결제수단정산 도전 문제 (`PaymentABC`) | 지금은 객체 생성이 막혀 드러나지 않지만, `fee()`를 구현한 자식이 `settle_amount()`를 부르면 `None`이 나올 구조 | `self.amount - self.fee()` 앞에 `return`이 없음 | `return self.amount - self.fee()` |
| 결제수단정산 도전 문제 (`GiftCardPayment`) | 기대한 `NotImplementedError` 대신 `TypeError: unsupported operand type(s) for -: 'int' and 'NoneType'` | 실행 당시 부모의 `fee()`가 에러 대신 `None`을 돌려주고 있었음 (출력이 지금의 `Payment` 코드보다 먼저 실행된 결과) | 부모 `fee()`에서 `raise NotImplementedError` 후 셀 다시 실행 |
| 결제수단정산 문제 4 | 통과는 했지만 의미 없는 `try/except` | `return 0`은 에러가 날 수 없는데 `NotImplementedError`를 잡도록 감쌈 | `def fee(self): return 0` |
| 9_다형성 (해결책 1 셀) | `NotImplementedError: 자식 클래스에서 구현되지 않았습니다.`로 셀이 중간에 멈추고, `try` 부분은 실행되지 않음 | 빈칸 `except ___`를 채우지 않았고, `try` 밖에서 `fish.speak()`를 먼저 호출 | `except NotImplementedError as e:` 채우고 바깥 `fish.speak()` 삭제 |

> 다형성 덕분에 "새 종류 추가 = 클래스 1개 + 리스트 1줄"이 되는 것은 확인 셀로 직접 봤습니다. 반대로 부모 메서드 하나(`return` 누락)를 틀리면 **모든 자식이 같이 틀린다**는 것도 알게 됐습니다.

## 3. 퀴즈·예측 기록

| 문제 | 내 답 | 결과 |
|---|---|---|
| 새 모델 추가 시 고칠 곳 | elif 구문 하나 추가 | 맞음 |
| 모델 20개면 몇 줄? | elif × 16개 = 32줄 추가 + 리스트에도 16개 추가 | 맞음 (분기 1개 = 2줄) |
| `Fish`에 `speak()`가 없으면? | 부모 `Animal.speak()`가 에러 없이 실행된다 → 의도하지 않은 동작이라 위험 | 맞음 (그래서 다음 단계가 `NotImplementedError`) |
| 공통 부모 없이 동작하는 이유 | 메서드 이름만 같으면 실행된다 (덕 타이핑) | 맞음 |
| 이해도 퀴즈 Q1~Q5 | **아직 작성하지 않음** | — |

## 4. 다음에 할 것
- `9_다형성_실습`의 실습 1~3 (도형 넓이, AI 라우터 리팩터링, 챗봇 매니저)과 퀴즈 Q1~Q5 풀기
- `다형성_제품도메인` 실습 2-1(도서 클래스) ~ 5-1, `Order` 영수증까지 풀기
- 위 표의 실수 4건 고치기 (특히 `PaymentABC.settle_amount()`의 `return` 누락)
- 다음 주제 SOLID(`week_solid_design_pattern`)에서 LSP를 다른 원칙들과 함께 정리
