"""
[LAB 4] 여러 클라이언트를 동시에 받는 서버 (threading)
=====================================================================
문제
  LAB 2 서버는 accept() → handle_client() 가 끝날 때까지 다음 손님을 못 받습니다.
  (한 명이 접속해 있으면 두 번째 클라이언트는 응답을 못 받고 기다림)

해결
  접속할 때마다 '스레드(일꾼)'를 하나씩 만들어 handle_client() 를 맡깁니다.
  메인 스레드는 곧바로 다시 accept() 로 돌아가 다음 손님을 받습니다.

        메인 스레드:  accept → 스레드 생성 → accept → 스레드 생성 → ...
        스레드 #1  :  recv/send ... (손님 A 전담)
        스레드 #2  :  recv/send ... (손님 B 전담)

실행
  터미널 A: python threaded_echo_server.py
  터미널 B, C, D: python ../lab2_echo/echo_client.py 9002   (또는 python load_test.py)
=====================================================================
"""
import socket
import threading

HOST = "127.0.0.1"
PORT = 9002
BUFFER_SIZE = 1024
IDLE_TIMEOUT = 60      # 대기시간 : 60초만 스레드를 붙여주고, 60초가 넘어가면 빼겠다. 클라이언트가 60초 동안 아무것도 안 보내면 연결 정리


class ThreadedEchoServer:
    def __init__(self, host: str = HOST, port: int = PORT):
        self.host = host
        self.port = port
        self.server_sock: socket.socket | None = None
        self.active = 0                     # 현재 접속 중인 클라이언트 수 (= 트래픽)
        self.lock = threading.Lock()        # 여러 스레드가 self.active 를 동시에 바꾸지 않도록 보호
        self.running = False

    def start(self) -> None:
        """
        [STEP 1] LAB 2와 같이 socket → SO_REUSEADDR → bind → listen.
        추가: self.server_sock.settimeout(1.0)
          → accept() 가 1초마다 socket.timeout 예외를 내며 깨어납니다.
            Windows 에서는 accept() 중 Ctrl+C 가 안 먹히는데, 이렇게 하면 종료가 잘 됩니다.
        """
        # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_sock.bind((self.host, self.port))
        self.server_sock.listen()        
        self.server_sock.settimeout(1.0)
        self.running = True        
        print(f"[서버] {self.host}:{self.port} 대기 중 (멀티 클라이언트)  Ctrl+C 종료")



    def _change_active(self, delta: int) -> int:
        """
        [STEP 2] 접속자 수를 delta 만큼 바꾸고 바뀐 값을 return 합니다.
        반드시 with self.lock: 안에서 바꾸세요. (경쟁 조건 race condition 방지)
        """
        # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
        with self.lock:
            self.active += delta
            return self.active
        
        raise NotImplementedError("STEP 2: with self.lock 안에서 self.active 변경")



    def handle_client(self, conn: socket.socket, addr: tuple) -> None:
        """
        [STEP 3] (스레드 안에서 실행) 한 클라이언트를 전담합니다.
          - 시작할 때 count = self._change_active(+1) 후 접속 로그 출력
          - conn.settimeout(IDLE_TIMEOUT)
          - while 루프: recv → b'' 이면 종료 / 아니면 sendall
          - socket.timeout → "응답 없음" 로그 후 종료
          - ConnectionResetError → 상대가 강제로 끊은 경우 (창을 그냥 닫음 등)
          - finally: conn.close(), self._change_active(-1)
        """
        name = threading.current_thread().name   # os가 스레드 네임 부여
        # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
        
        count = self._change_active(+1)
            # count 변수에 저장하는 이유 : 현재 접속자 수를 집계하기 위해서이다
            # 공유변수인 _change_active가, 다른 스레드에 의해 print 전에 변경될 수 있다 
            # 공유변수 : 여러 스레드가 동시에 사용하는 변수
            # count로 _change_active를 잠그고, count를 출력한다.
            # _change_active는 바뀌더라도 / count 값은 고정되어 있다
            
            # 로그를 찍어놓기 위해서, count, name 이런 변수에 남겨놓는다
        print(f"[접속] : 현재 접속자 = {count}")
        print(f"[접속] {addr[0]}: {addr[1]} 담당 : {name}")
        
        conn.settimeout(IDLE_TIMEOUT)
        try:
            with conn:
                while True:
                    data = conn.recv(BUFFER_SIZE)
                    if not data:
                        break
                    print(f"[수신] {addr[0]} : {addr[1]} -> {data.decode('utf-8', errors='replace')}")
                    conn.sendall(data)
                
        except socket.timeout:
            print(f"[타임아웃] {addr[0]}: {addr[1]} {IDLE_TIMEOUT}초 동안 응답 없음")
        except ConnectionResetError as e:
            print(f"[강제 종료] {addr[0]}: {addr[1]} -> 연결이 갑자기 끊김(RST)")
        finally:
            conn.close()
            count = self._change_active(-1)
            print(f"[업무종료] {addr[0]} : {addr[1]} {name} 직원의 업무가 종료되었습니다.")
        
        raise NotImplementedError("STEP 3: 스레드에서 클라이언트 전담 처리")




    def serve_forever(self) -> None:
        """
        [STEP 4] accept 할 때마다 스레드를 만들어 handle_client 를 실행합니다.
          while self.running:
              try:
                  conn, addr = self.server_sock.accept()
              except socket.timeout:
                  continue                       # 1초마다 깨어나 Ctrl+C 확인
              t = threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True)
              t.start()
          daemon=True : 메인 프로그램이 끝나면 스레드도 같이 끝나게 함
        """
        self.start()
        try:
            # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
            while self.running:
                try:
                    conn, addr = self.server_sock.accept()
                except socket.timeout:
                    continue                       # 1초마다 깨어나 Ctrl+C 확인
                t = threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True)  # 스레드를 생성해서, 임무를 부여하는 줄 (스레드에게 업무 전달)
                t.start() # 스레드 시작
                            
                             # .Thread = 클래스 (대문자로 시작)
                             # target=self.handle_client : ()가 없는 이유 = 내부에서 실행하기 때문에 ()를 쓰지 않음
                             # args=(conn, addr) : handle_client에 입력될 인자
                             # daemon = True : 백그라운드에서 실행 (백그라운드 프로세서) / 자신의 lifecycle을 갖겠다 / 대몬 = 사용자의 개입 없이 특정 작업을 수행하는 프로그램
                             # daemon 프로세서 : 터미널셋이 완전 분리된 시스템 프로세스 / os가 운영 / 사용자가 개입할 수 없음
        except KeyboardInterrupt:
            print("\n[서버] 종료합니다")
        finally:
            self.running = False
            self.server_sock.close()
            
        raise NotImplementedError("STEP 4: accept → Thread(target=handle_client).start()")


if __name__ == "__main__":
    ThreadedEchoServer().serve_forever()
