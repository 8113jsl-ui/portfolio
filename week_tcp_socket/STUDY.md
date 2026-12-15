# 스터디 노트: TCP 소켓 네트워크 프로그래밍

`socket` 모듈만으로 HTTP 요청을 직접 보내 보고, 에코 서버 → 줄 단위 프로토콜 서버 → 스레드 멀티 클라이언트 서버 → 채팅 서버 순서로 서버를 키워 가며 연습했습니다.
실습 코드에 남긴 내 주석, TODO 자리에 작성한 코드, 그리고 강사 완성본과의 차이를 근거로 정리했습니다.

| 순서 | 파일 | 한 일 |
|---|---|---|
| 1 | [lab/lab1_socket_basics/my_network_info.py](lab/lab1_socket_basics/my_network_info.py) | 호스트 이름·내 IP 조회, 사설 IP 대역(RFC 1918) 판별 |
| 2 | [lab/lab1_socket_basics/raw_http_client.py](lab/lab1_socket_basics/raw_http_client.py) | DNS 조회 → TCP 연결 → HTTP 요청 → 응답 조각 수신 → 종료를 소켓으로 직접 실행 |
| 3 | [lab/lab2_echo/](lab/lab2_echo/) | 에코 서버(포트 9000)·클라이언트. `bind → listen → accept → recv/sendall` |
| 4 | [lab/lab3_protocol/](lab/lab3_protocol/) | 줄바꿈 구분자·4바이트 길이 헤더 프로토콜, 명령어 서버(포트 9001, 명령 6개). `(내가 작성)` 파일과 강사 완성본이 함께 있음 |
| 5 | [lab/lab4_multi_client/](lab/lab4_multi_client/) | 접속마다 스레드를 만드는 에코 서버(포트 9002), `Lock`으로 접속자 수 보호, 동시 접속 테스트 도구 |
| 6 | [lab/lab5_chat/](lab/lab5_chat/) | 닉네임·브로드캐스트 채팅 서버(포트 9003)·클라이언트 |
| 7 | [homework/work1/health_check.py](homework/work1/health_check.py) | 과제 1: socket만으로 웹서버 4곳 헬스체크 (UP / WARN / DOWN 표) |
| 8 | [homework/work2/stock_server.py](homework/work2/stock_server.py) | 과제 2: 바코드 재고 조회 TCP 서버 (포트 9100) — **미완성** |
| 9 | [tools/ping.py](tools/ping.py) | `subprocess`로 `ping`을 돌려 대상 3곳의 응답 여부 출력 |

## 1. 배운 개념

### 소켓 = IP + 포트
- `socket.socket(AF_INET, SOCK_STREAM)`은 IPv4 + TCP, `SOCK_DGRAM`은 UDP라는 것을 주석으로 정리했습니다.
- `getsockname()`은 내 쪽, `getpeername()`은 상대 쪽 (IP, 포트)입니다. 클라이언트 쪽 포트는 OS가 고른 임시 포트입니다.
- `127.0.0.1`(나 자신)과 사설 IP(`192.168.0.XX` 같은 대역)를 구분하는 함수를 직접 작성했습니다.
  - `a == 10 or (a == 172 and 16 <= b <= 31) or (a == 192 and b == 168)`

### HTTP 요청을 소켓으로 직접 보내기 (LAB 1)
- 순서: ① `gethostbyname`(DNS) → ② `connect`(3-way Handshake) → ③ `sendall` → ④ `recv` 반복 → ⑤ `with` 블록 종료로 `close`
- 응답은 한 번에 오지 않고 여러 조각으로 옵니다. `recv(4096)`을 `b''`이 나올 때까지 반복해 리스트에 모은 뒤 `b"".join()`으로 합쳤습니다.
- 내 주석: "응답은 한번에 전송 x -> 패킷 단위로 점진적으로 전송", "한글 : 3바이트 / 영어 : 1바이트"

### 서버 소켓의 흐름 (LAB 2)
- `socket → setsockopt(SO_REUSEADDR) → bind → listen → accept → recv/sendall → close`
- `accept()`는 **새 소켓**(`conn`)을 돌려줍니다. 서버 소켓은 접속을 기다리기만 하고, 대화는 `conn`이 합니다.
- `recv()`가 `b''`을 돌려주면 상대가 연결을 끊은 것이라 `break`합니다.
- 이 버전은 `handle_client`가 끝날 때까지 다음 `accept()`로 못 가서 **한 번에 한 명**만 처리합니다.

### 프로토콜 설계와 줄 단위 framing (LAB 3)
- TCP는 스트림이라 `send` 횟수와 `recv` 횟수가 같지 않습니다. 그래서 메시지 끝을 표시하는 규칙이 필요합니다.
  - 방법 1: 끝에 `\n`을 붙이는 구분자 방식 (`send_line` / `LineReader`)
  - 방법 2: 앞 4바이트(`struct.Struct("!I")`)에 본문 길이를 적는 길이 헤더 방식 (`send_msg` / `recv_exact` / `recv_msg`)
- `LineReader`는 받은 bytes를 `self.buffer`에 쌓고, 첫 `\n`에서 자른 **나머지를 버퍼에 남겨 다음 호출에 씁니다.**
  - 내 주석: "남은 버퍼를 자르지 않고, 다음 호출 때 사용하겠다 (문맥 유지를 위해) -----> !!!매우 중요!!!"
  - 예시로 적은 것: `b"TIME\nCA"` + `b"L\n..."` → `CA`는 버퍼에 남았다가 다음 조각과 이어져 `CALC`가 됩니다.
- 길이 헤더 방식에서 길이는 **글자 수가 아니라 바이트 수**로 재야 합니다. (`text.encode()` 후 `len`)
- 명령어 서버는 `dispatch()`(문자열 → 응답 문자열)를 네트워크 코드와 분리했습니다. 응답은 모두 `OK ...` 또는 `ERR ...`로 시작합니다.
- `CALC`는 `eval()`을 쓰지 않고 `split()`으로 `[a, op, b]` 세 조각만 허용해 계산합니다.

### 스레드로 여러 클라이언트 동시에 받기 (LAB 4)
- 메인 스레드는 `accept()`만 반복하고, 접속마다 `threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True)`로 일꾼 스레드에 넘깁니다.
  - 내 주석: "`target=self.handle_client` : ()가 없는 이유 = 내부에서 실행하기 때문"
- 접속자 수 `self.active`는 여러 스레드가 함께 바꾸므로 `with self.lock:` 안에서만 바꿉니다.
  - 바뀐 값을 `count` 변수에 받아 두고 출력하는 이유를 주석으로 적었습니다: "공유변수가 다른 스레드에 의해 print 전에 변경될 수 있다"
- `server_sock.settimeout(1.0)`: `accept()`가 1초마다 깨어나 Windows에서도 Ctrl+C가 먹히게 합니다.
- `conn.settimeout(60)`(IDLE_TIMEOUT): 60초 동안 아무것도 안 보내면 연결을 정리합니다. `socket.timeout`, `ConnectionResetError`(RST)를 따로 잡았습니다.
- 동시 접속 테스트 도구(`load_test.py`): 클라이언트 N명(기본 5)이 각 3회씩, 메시지 사이 0.2초 쉬며 에코를 확인하고 `time.perf_counter()`로 걸린 시간을 잽니다. `t.join()`으로 가장 늦은 스레드까지 기다립니다.

### 채팅 서버와 브로드캐스트 (LAB 5, TODO 직접 구현)
- 스타형 구조: 모든 클라이언트는 서버 하나에 연결하고, 서버가 받은 메시지를 전원에게 다시 보냅니다.
- `HOST = "0.0.0.0"`이면 모든 랜카드에서 접속을 받습니다. (LAB 2의 `127.0.0.1`은 내 PC 안에서만)
- `broadcast()`는 lock 안에서 `list(self.clients)`로 **복사본만 만들고** lock을 바로 풀고 나서 보냅니다. 보내다 실패한 소켓은 `remove()`로 정리합니다.
- `register()`는 "이미 있는 닉네임인지 확인"과 "등록"을 **lock 하나 안에서 한 번에** 합니다. 둘을 따로 하면 두 스레드가 같은 닉네임을 동시에 통과할 수 있기 때문입니다.
- 클라이언트는 `input()`이 멈춰 있는 동안에도 메시지를 받으려고 **수신 전용 스레드**를 하나 더 둡니다. 스레드끼리 연결 상태는 `threading.Event`로 공유합니다.

### 과제 1에서 정리한 예외 순서
- `socket.gaierror`(DNS 실패), `ConnectionRefusedError`, `socket.timeout`은 모두 `OSError`의 자식이라 **`OSError`를 가장 마지막에** 잡아야 각각 다른 메시지를 붙일 수 있습니다.
- 상태 줄만 필요하므로 전체 응답이 아니라 첫 `\r\n`까지만 읽었습니다. (`LineReader`와 같은 원리)

## 2. 막혔던 곳과 실수

코드에 남아 있는 실수들입니다. 같은 실수가 여러 파일에서 반복된 것이 보여서 아래에 따로 묶었습니다.

| 파일 | 증상 | 원인 | 고치는 법 |
|---|---|---|---|
| lab1 `my_network_info.py` | 주석에는 "UDP 소켓을 만듦"이라고 적었는데 실제로는 TCP 연결을 시도함 | `get_local_ip()`에서 `SOCK_DGRAM` 대신 `SOCK_STREAM` 사용. TCP는 `connect()` 때 실제로 8.8.8.8:80과 Handshake를 하고, 타임아웃도 없음 | `socket.SOCK_DGRAM` (LAB 5 완성본 `get_local_ip()`도 UDP 사용) |
| lab1 `raw_http_client.py` | 요청 첫 줄이 줄바꿈으로 끝나지 않고 경로가 `//`가 됨 | `f"GET {path}/ HTTP/1.1\\r\\n"` — docstring에 있던 `\\r\\n`(글자 그대로의 역슬래시)을 그대로 옮겼고, `path` 뒤에 `/`를 하나 더 붙임 | `f"GET {path} HTTP/1.1\r\n"` (과제 1 `build_request`에서는 이렇게 맞게 작성함) |
| lab2 `echo_server.py` (주석 처리된 첫 버전) | `start()`에서 `listen()` 직후 `NotImplementedError`로 서버가 멈춤 | TODO 아래의 `raise NotImplementedError(...)` 줄을 지우지 않음 (STEP 1·2·3 모두) | 같은 파일 아래쪽의 두 번째 버전에서 `raise` 줄을 지우고 다시 작성해 해결함 |
| lab2 `echo_client.py` | 서버에 연결은 되지만 바로 `[미완성] STEP 1: ...`이 출력되고 끝남 | `connect()`에서 `connect` 다음 줄에 `raise NotImplementedError`가 남아 있음 | `raise` 줄 삭제 |
| lab3 `protocol(내가 작성).py` | `read_line()`이 줄바꿈을 받아도 끝나지 않고 계속 기다림 | `b"\\n"`(역슬래시 + n, 2바이트)으로 찾고 자름. 실제 줄바꿈 `b"\n"`과 다른 값. `rstrip("\\r")`도 같음. docstring의 이스케이프 표기를 그대로 복사 | `b"\n"`, `rstrip("\r")` (강사 완성본 `protocol.py`) |
| lab3 `protocol(내가 작성).py` | `send_line()`, `send_msg()`가 보낸 직후 매번 예외 발생 | `sendall()` 뒤의 `raise NotImplementedError`를 지우지 않음 | `raise` 줄 삭제 |
| lab3 `command_server(내가 작성).py` | 모르는 명령을 보내면 `{command}`가 글자 그대로 나옴 | 문자열 앞에 `f`를 빠뜨림 | `f"ERR 알 수 없는 명령: {command}"` |
| lab3 `command_server(내가 작성).py` | `CALC 1 / 0`, `CALC abc` 같은 요청에 `ERR` 응답 대신 서버가 예외로 종료될 수 있음 | `self.calc(arg)`를 `try`로 감싸지 않음 (주석에 "에러 발생하면 ERR"이라고만 적음). `serve_forever`는 `KeyboardInterrupt`만 잡음 | 완성본처럼 `ZeroDivisionError` → `"ERR 0으로 나눌 수 없습니다"`, `ValueError` → `f"ERR {e}"` |
| lab3 `command_server(내가 작성).py` | 첫 클라이언트가 끊기거나 `QUIT`하면 서버 전체가 종료됨 | `handle_client`의 `while` 다음에 `raise NotImplementedError`가 남아 있음 | `raise` 줄 삭제 |
| lab4 `threaded_echo_server.py` | 클라이언트가 나갈 때마다 스레드에서 예외가 나고, Ctrl+C 종료 때도 예외가 남음 | `handle_client`의 `finally` 뒤, `serve_forever`의 `finally` 뒤에 `raise NotImplementedError`가 남아 있음 | 두 `raise` 줄 삭제 |
| lab4 `load_test.py` | 실패한 클라이언트가 왜 실패했는지 알 수 없음 | `except Exception as e:`로 받고도 결과에 `"FAIL"`만 넣음 (docstring은 오류 문자열을 넣으라고 함) | `f"FAIL {e}"`처럼 `e`를 함께 기록 |
| 과제 2 `stock_server.py` | 파일을 실행하면 `IndentationError` (98번째 줄 `if` 아래가 비어 있음) | `handle_command` 작성 도중 멈춤. `cmd == f"STOCK {code}"`는 첫 단어와 "STOCK 코드" 전체를 비교하고, `code`는 정의되지 않음 | `if cmd == "STOCK":` 후 `parts[1].upper()`로 코드를 꺼내는 방식으로 다시 작성. STEP 3·4도 남아 있음 |

> **반복된 실수 1 — TODO의 `raise` 줄 남기기 (5개 파일)**: 코드를 다 쓰고도 아래 `raise NotImplementedError` 줄을 지우지 않은 곳이 가장 많았습니다. `return` 뒤에 남은 경우는 실행되지 않아 문제가 없지만, `sendall()`·`while`·`finally` 뒤에 남은 경우는 프로그램이 멈춥니다.
>
> **반복된 실수 2 — docstring의 `\\n`, `\\r\\n` 복사 (2개 파일)**: docstring 안에서는 `\\n`이 화면에 `\n`으로 보이게 하려는 표기인데, 이를 코드에 그대로 옮겨 실제 줄바꿈과 다른 값이 됐습니다.

### 내 버전 vs 강사 완성본 (lab3)

| 항목 | 내 버전 | 완성본 |
|---|---|---|
| `dispatch` 입력 정리 | `line.partition(" ")` | `line.strip().partition(" ")` — 앞뒤 공백 제거 후 나눔 |
| CALC 오류 처리 | 없음 | `ZeroDivisionError`, `ValueError`를 각각 `ERR` 응답으로 변환 |
| 서버 로그 | 접속·종료만 출력 | 요청마다 `'요청' → '응답'`을 출력 |
| `read_line` 디코딩 | `decode(ENCODING)` | `decode(ENCODING, errors="replace")` — 깨진 바이트가 와도 예외 없음 |
| `calc` 본문 | 완성본과 거의 같음 (오류 메시지 문구만 다름) | — |

- 참고: 파일 이름에 괄호가 있는 `protocol(내가 작성).py`는 `import`할 수 없어서, `command_server(내가 작성).py`의 `from protocol import ...`은 완성본 `protocol.py`를 불러옵니다.

## 3. 과제(homework) 정리

### 과제 1 — 사내 웹서버 아침 헬스체크 (`health_check.py`, 완성)
- 조건: `requests` 없이 `socket`만 사용. 대상 4곳의 상태 코드와 응답 시간을 표로 출력.
- 대상과 기대 결과 (파일에 적힌 대로)

  | 대상 | 기대 |
  |---|---|
  | `127.0.0.1:8080/` (`python -m http.server 8080`) | UP |
  | `localhost:8080/no-such-page` | WARN (404) |
  | `127.0.0.1:8081/` (아무도 없는 포트) | DOWN (연결 거부) |
  | `intranet.invalid:80/` | DOWN (DNS 실패) |
- 작성한 것: `build_request`(HTTP 요청 bytes), `read_status_line`(첫 `\r\n`까지만 버퍼에 쌓아 읽기), `parse_status`(`split(" ", 2)` 후 `int`, 형식이 이상하면 `ValueError`로 통일), `judge`(200~399 UP, 그 외 WARN, `None` DOWN), `check`(예외별 note).
- `parse_status`에서는 `IndexError`와 `ValueError`를 모두 `ValueError`로 바꿔 `raise ... from e`로 넘겼습니다. 주석으로 이유를 적었습니다: "둘 다 형식 이상이므로 ValueError로 통일해 호출한 쪽(check)에 넘긴다"
- 실행 결과 출력은 저장되어 있지 않습니다.

### 과제 2 — 물류센터 재고 조회 서버 (`stock_server.py`, 미완성)
- 프로토콜: `STOCK`, `IN`, `OUT`, `LIST`, `QUIT` (한 줄 = 한 메시지, `OK`/`ERR`로 시작), 재고 5개 이하면 `(재고 부족 경고)`를 붙임.
- 완성한 것: `parse_qty` (1 미만이면 `ValueError("수량은 1 이상의 정수")`)
- 남은 것: `handle_command`(작성 중 문법 오류로 멈춤), `handle_client`(STEP 3), `serve_forever`(STEP 4)
- 문서에 나온 `stock_client.py`, `test_stock.py`, 그리고 import하는 `protocol.py`가 이 폴더에는 없습니다.

## 4. 다음에 할 것
- 위 표의 실수들 고치기. 특히 남아 있는 `raise NotImplementedError` 줄을 파일마다 검색해서 지우기
- 과제 2 `handle_command` → `handle_client` → `serve_forever` 순서로 마저 작성하고, LAB 3에서 쓴 `dispatch` 구조를 그대로 적용하기
- `load_test.py`로 LAB 2 서버(9000)와 LAB 4 서버(9002)의 전체 소요 시간을 실제로 재서 기록하기 (지금은 결과가 남아 있지 않음)
- LAB 5와 과제 2는 `protocol.py`를 import하므로 같은 폴더에 두거나 실행 경로를 정리하기
- LAB 5 채팅 서버를 완성본 없이 직접 다시 작성해 보기
