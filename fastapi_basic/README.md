# fastapi_basic

FastAPI 학습 기록 저장소입니다.

## 구성

| 폴더 | 내용 |
|---|---|
| [step_user_mysql/v1](step_user_mysql/v1) | 회원 관리 v1 — `main.py` 한 파일에 DB·검증·API·화면을 모두 구현 |
| [step_user_mysql/v2](step_user_mysql/v2) | 회원 관리 v2 — 역할별 계층(config / database / schemas / security / crud / services / routers)으로 분리. [API 테스트 결과서](step_user_mysql/v2/docs/api-test.md) 포함 |
| [step_user_mysql/study](step_user_mysql/study) | 스터디 노트 — v1→v2 구조 비교, 핵심 개념, 트러블슈팅 |
| [step_thread](step_thread) | 스레드 — Queue 생산자·소비자, `def`와 `async def` 비교, 한정 수량 주문 처리 |
| [step_auth](step_auth) | 인증 — HTTP Basic, JWT 발급과 검증, 로그인과 관리자 권한, Refresh Token |

## 스레드 실습 결과

**한정 수량 주문 처리** ([08_practice_order_system.py](step_thread/08_practice_order_system.py)): 재고 15개에 주문 20건이 동시에 들어오는 상황입니다.

| 방식 | 성공 | 남은 재고 | 시간 |
|---|---|---|---|
| 주문 전체를 Lock으로 보호 | 15 | 0 | 2.64초 |
| Lock 없음 | 19 | -4 | 0.82초 |
| 재고 예약만 Lock으로 보호 | 15 | 0 | **0.65초** |

결제를 기다리는 시간을 Lock 밖으로 옮겨 재고는 정확하게 지키면서 처리 시간을 줄였습니다.

**FastAPI 동시 요청** ([07_fastapi_threadpool](step_thread/07_fastapi_threadpool)): 1초 걸리는 API에 요청 5개를 동시에 보낸 결과입니다.

| 방식 | 시간 | 처리한 스레드 |
|---|---|---|
| `def` + `time.sleep` | 1.96초 | 5개 |
| `async def` + `time.sleep` | 5.82초 | 1개 |
| `async def` + `await asyncio.sleep` | 1.85초 | 1개 |

`async def` 안에서 `time.sleep`을 쓰면 이벤트 루프가 멈춰 요청이 하나씩 처리됩니다.

## 인증 실습 결과

| 단계 | 내용 | 테스트 |
|---|---|---|
| [02_basic_auth](step_auth/02_basic_auth) | 요청마다 아이디와 비밀번호를 보내는 방식 | 7개 통과 |
| [03_jwt_basics](step_auth/03_jwt_basics) | JWT 구조, 만료와 위조 구분 | 10개 통과 |
| [04_jwt_api](step_auth/04_jwt_api) | 로그인 API, 401과 403 구분 | 11개 통과 |
| [05_refresh_token](step_auth/05_refresh_token) | 토큰 교체, 재사용 감지, 동시 요청 처리 | 16개 통과 |

Refresh Token에서는 요청이 겹칠 때 두 가지 문제를 찾아 Lock으로 막고 테스트로 남겼습니다.

- 같은 토큰으로 동시에 갱신하면 새 토큰이 두 번 발급될 수 있었습니다.
- 로그아웃 처리 중 다른 토큰이 발급되면 500 오류가 났습니다.

이 Lock은 서버 프로세스 하나 안에서만 동작합니다. 서버를 여러 개 띄우면 DB나 Redis에서 처리해야 합니다.

### 테스트 실행

```bash
cd step_auth
pip install -r requirements.txt
cd 05_refresh_token
pytest -v
```

## 참고

- DB 비밀번호 등 민감한 값은 `your_db_password`처럼 자리 표시자로 바꿔 두었습니다. 실행할 때는 본인 값으로 바꾸거나 환경변수로 지정하세요.
