# TCP 소켓 네트워크 프로그래밍

> 소켓 기초부터 줄 단위 프로토콜, 멀티 클라이언트 서버, 채팅 서버까지 직접 구현

학습 과정과 실수 기록은 [STUDY.md](STUDY.md)에 있습니다.

## 문제 정의

`requests.get()` 한 줄 뒤에서 실제로 무슨 일이 일어나는지 모르면, 연결 거부·시간 초과·응답이 쪼개져 오는 상황을 다룰 수 없습니다.
또 TCP는 스트림이라 보낸 횟수와 받는 횟수가 같지 않아 **메시지가 어디서 끝나는지** 정하지 않으면 명령을 주고받을 수 없고, 서버가 한 번에 한 명만 처리하면 다른 사용자는 기다려야 합니다.

## 해결

- `socket`만으로 **DNS 조회 → TCP 연결 → HTTP 요청 → 응답 조각 수신 → 종료**를 한 단계씩 실행했습니다.
- `bind → listen → accept → recv/sendall` 흐름으로 **에코 서버**를 만들었습니다.
- 메시지 끝에 `\n`을 붙이는 **줄 단위 프로토콜**(`send_line` / `LineReader`)과 4바이트 **길이 헤더** 방식(`send_msg` / `recv_msg`)을 만들고, `OK`/`ERR`로 응답하는 명령어 서버(HELP, TIME, ECHO, UPPER, CALC, QUIT)를 작성했습니다.
- 접속마다 **스레드**를 만들어 여러 클라이언트를 동시에 처리하고, 공유하는 접속자 수는 `threading.Lock`으로 보호했습니다.
- 채팅 서버에서 닉네임 등록과 **브로드캐스트** 구조를 정리했습니다. (LAB 5의 TODO를 직접 구현)
- 과제로 socket만 쓰는 **웹서버 헬스체크**를 작성했습니다. (DNS 실패 / 연결 거부 / 시간 초과를 예외별로 구분)

## 설계도

LAB 3 명령어 서버의 흐름입니다. 두 프로그램이 `protocol.py`의 줄 단위 규칙으로 대화합니다.

```mermaid
sequenceDiagram
    participant C as command_client
    participant S as command_server (127.0.0.1:9001)

    Note over S: socket → bind → listen
    C->>S: connect() (3-way Handshake)
    Note over S: accept() → conn 새 소켓
    loop QUIT 전까지
        C->>S: send_line("CALC 3 + 5")  → b"CALC 3 + 5\n"
        Note over S: LineReader.read_line()<br/>\n까지 버퍼에 쌓고 자름
        Note over S: dispatch() → calc()
        S->>C: send_line("OK 8")
    end
    C->>S: QUIT
    S->>C: OK BYE
    Note over S: conn.close()
```

LAB 4·5에서 여러 클라이언트를 받는 구조입니다.

```mermaid
flowchart LR
    M["메인 스레드<br/>accept() 반복<br/>(1초 timeout)"] -->|접속마다| T1["스레드 #1<br/>handle_client(A)"]
    M -->|접속마다| T2["스레드 #2<br/>handle_client(B)"]
    T1 -->|with lock| SH[("공유 상태<br/>active 수 / clients 닉네임")]
    T2 -->|with lock| SH
    T1 -->|"broadcast()"| ALL["접속한 전원에게 send_line"]
```

## 정량 성과

| 항목 | 결과 |
|---|---|
| 실습(lab) | 5개 (소켓 기초, 에코, 프로토콜, 멀티 클라이언트, 채팅) |
| 사용 포트 | 9000 에코 · 9001 명령어 · 9002 멀티 에코 · 9003 채팅 · 9100 재고(과제 2) |
| 명령어 서버 명령 | 6개 (HELP, TIME, ECHO, UPPER, CALC, QUIT) |
| 프로토콜 방식 | 2가지 (줄바꿈 구분자, 4바이트 길이 헤더) |
| 동시 접속 테스트 기본값 | 클라이언트 5명 × 3회, 메시지 간격 0.2초 (실행 결과는 기록되지 않음) |
| 멀티 서버 타임아웃 | `accept` 1초, 유휴 연결 60초 |
| 과제 | 2개 중 1개 완성 (헬스체크 대상 4곳), 1개 진행 중 |
| 스스로 찾은 실수 | 12건 (1건은 같은 파일에서 고침) → [STUDY.md](STUDY.md#2-막혔던-곳과-실수) |

## 기술 스택

Python 3.10 이상 (`str | None` 타입 표기 사용), `socket`, `threading`, `struct`, `argparse`, `subprocess`

## 파일 구성

| 파일 | 내용 |
|---|---|
| `lab/lab1_socket_basics/` | 네트워크 정보 조회, 소켓으로 HTTP 요청 |
| `lab/lab2_echo/` | TCP 에코 서버·클라이언트 |
| `lab/lab3_protocol/` | 줄 단위 프로토콜, 명령어 서버·클라이언트 (`(내가 작성)` 파일 = 내 버전, 나머지 = 완성본 참고 자료) |
| `lab/lab4_multi_client/` | 스레드 기반 멀티 클라이언트 서버, 부하 테스트 |
| `lab/lab5_chat/` | 브로드캐스트 채팅 서버·클라이언트 |
| `homework/work1/health_check.py` | 사내 웹서버 헬스 체크 |
| `homework/work2/stock_server.py` | 바코드 재고 관리 TCP 서버 (미완성) |
| `tools/ping.py` | 서버 ping 아침 점검 |
| `STUDY.md` | 학습 노트: 배운 개념, 실수와 원인, 내 버전 vs 완성본 비교, 과제 정리 |

## 실행 방법

서버와 클라이언트는 터미널을 나눠서 실행합니다.

```bash
# LAB 2 에코
python lab/lab2_echo/echo_server.py
python lab/lab2_echo/echo_client.py

# LAB 3 명령어 서버 (protocol.py 가 같은 폴더에 있어야 하므로 폴더로 이동)
cd lab/lab3_protocol
python command_server.py
python command_client.py      # HELP, TIME, ECHO 안녕, CALC 10 / 4, QUIT

# LAB 4 멀티 클라이언트 + 동시 접속 테스트
python lab/lab4_multi_client/threaded_echo_server.py
python lab/lab4_multi_client/load_test.py --port 9002 --clients 5

# 과제 1 헬스체크
python -m http.server 8080
python homework/work1/health_check.py
```

LAB 5 채팅은 `protocol.py`를 import하므로 `lab/lab3_protocol/protocol.py`를 같은 폴더에 두고 실행합니다. 다른 PC에서 접속할 때는 `python chat_client.py 192.168.0.XX`처럼 서버 PC의 사설 IP를 넣습니다.
