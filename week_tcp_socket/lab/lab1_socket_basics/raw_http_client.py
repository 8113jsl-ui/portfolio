"""
[LAB 1] 소켓으로 직접 HTTP 요청 보내기
=====================================================================
목표
  - requests.post() / requests.get() 한 줄 뒤에서 실제로 일어나는 일을
    socket 모듈로 하나씩 직접 실행해 봅니다.
  - 순서:  ① DNS 조회  →  ② TCP 연결(3-way Handshake)  →  ③ HTTP 요청 전송
           →  ④ 응답 수신  →  ⑤ 연결 종료(4-way)

실행
  python raw_http_client.py                 # 기본: example.com
  python raw_http_client.py neverssl.com    # 다른 HTTP(80) 사이트

배울 함수
  socket.gethostbyname(host)        도메인 → IP (DNS)
  socket.socket(AF_INET, SOCK_STREAM)  IPv4 + TCP 소켓 생성
  sock.connect((ip, port))          서버에 연결 (이 순간 SYN → SYN+ACK → ACK)
  sock.sendall(bytes)               데이터 전부 보내기
  sock.recv(n)                      최대 n바이트 받기. b'' 이면 상대가 연결 종료
  sock.getsockname() / getpeername()  내 쪽 / 상대 쪽 (IP, 포트)
=====================================================================
"""
import socket
import sys


# 대문자로 씀 : 고정값(상수)으로 쓰겠다 (전역변수)
HTTP_PORT = 80          # HTTP 기본 포트 (HTTPS는 443이지만 암호화가 필요하므로 이번 실습은 80)
BUFFER_SIZE = 4096      # recv() 한 번에 받을 최대 바이트 수


def resolve(host: str) -> str:    # 입력 = 문자열, 출력 = 문자열 / 실행에는 영향 없다
    # host : 도메인 주소 ex) www.google.com
    # -> str : IPv4 주소로 바꾸겠다
    # host: str : 문자열로 입력하겠다
    """
    [STEP 1] DNS 조회: 도메인 이름을 IP 주소 문자열로 바꿉니다.

    예) resolve("example.com")  ->  "93.184.215.14" (값은 바뀔 수 있음)   # 사이더 기본값 = /24

    힌트: socket.gethostbyname(host) 를 사용하세요.
    """
    # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
    return socket.gethostbyname(host)
    # raise NotImplementedError("STEP 1: socket.gethostbyname()으로 IP를 구해 return 하세요")


def build_http_request(host: str, path: str = "/") -> bytes:
    """
    [STEP 2] 서버에 보낼 HTTP 요청 메시지를 만듭니다. (응용 계층의 '데이터')

    HTTP 요청은 아래처럼 생긴 '문자열'입니다. 줄바꿈은 반드시 \\r\\n 이고,            # \\r\\n : 줄바꿈(앵커)
    헤더가 끝났다는 표시로 빈 줄(\\r\\n\\r\\n)이 꼭 필요합니다.

        GET / HTTP/1.1\\r\\n          # HTTP/1.1 프로토콜 기반
        Host: example.com\\r\\n       # 호스트 네임 : example.com
        Connection: close\\r\\n          <- 응답 후 서버가 연결을 끊도록 요청
        \\r\\n

    네트워크로는 str 이 아니라 bytes 만 보낼 수 있으므로 .encode() 로 바꿔 return 합니다.
    """
    # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) ===== 
    # raise NotImplementedError("STEP 2: 요청 문자열을 만들고 .encode('utf-8') 해서 return 하세요")
    
    # '가방 쌓기' 과정
    request = (
        f"GET {path}/ HTTP/1.1\\r\\n"           # GET 메서드를 통해서, HTTP/1.1 프로토콜로 요쳥  
        f"Host: {host}\r\n"                     # 호스트 사이트 지정
        "User-Agent: python-socket-lab/1.0\r\n" # 어떤 프로그램(python-socket-lab/1.0)이 서버에서 요쳥했는지 알려줌 (요청서 보낸 사람이 누군지 알려줌)
        "Connection: close\r\n"
        "\r\n"
    )
    # HTTP 형식 요청서 작성할 때, 정해진 형식 : GET - Host - User-Agent - Connection: close - \r\n (서버에 요청서를 보내는 것)
    return request.encode("utf-8")



def show_socket_info(sock: socket.socket) -> None:
    """
    연결된 소켓의 '내 주소:포트' 와 '상대 주소:포트' 를 출력합니다.
    이 값은 다른 터미널에서 `netstat -an` 으로 본 ESTABLISHED 줄과 같습니다.
    (이 함수는 완성되어 있습니다)
    """
    local_ip, local_port = sock.getsockname()        # 내 ip-port
    remote_ip, remote_port = sock.getpeername()      # 상대편 ip-port 지정
    print(f"    내 쪽   (Local)  : {local_ip}:{local_port}   <- OS가 자동으로 고른 임시 포트")
    print(f"    상대 쪽 (Foreign): {remote_ip}:{remote_port}")


# fetch 함수 역할 : DNS 조회 - 소켓 생성 - HTTP 요청서를 보내고 - 응답을 받고 - 끝내기
def fetch(host: str, path: str = "/", port: int = HTTP_PORT) -> str:
    """
    [STEP 3~5] 서버에 연결 → 요청 전송 → 응답을 끝까지 받아 문자열로 return 합니다.

    진행 순서
      3-1. ip = resolve(host)
      3-2. sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
           AF_INET = IPv4,  SOCK_STREAM = TCP
      3-3. sock.settimeout(5)  -> 5초 안에 응답이 없으면 예외 (무한 대기 방지)
      3-4. sock.connect((ip, port))  ★ 이 줄에서 3-way Handshake 가 일어납니다
      3-5. show_socket_info(sock)
      4-1. sock.sendall(build_http_request(host, path))
      4-2. while True 로 recv(BUFFER_SIZE) 를 반복해서 받은 조각을 리스트에 모읍니다.
           받은 값이 b'' (빈 bytes) 이면 서버가 연결을 끊은 것 → 반복 종료
           (응답이 '한 번에' 오지 않고 여러 패킷 조각으로 나뉘어 오기 때문!)
      5-1. 소켓을 닫습니다. with 문을 쓰면 자동으로 close() 됩니다.
      5-2. b"".join(조각들).decode("utf-8", errors="replace") 를 return

    힌트: with socket.socket(...) as sock:  형태를 쓰면 close()를 잊지 않습니다.
    """
    # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
    # raise NotImplementedError("STEP 3~5: 위 순서대로 fetch()를 완성하세요")
    
    # DNS 조회
    ip = resolve(host)
    print(f"[1] DNS 조회    : {host} -> {ip}")     # 도메인 주소 -> ip로 변경
    
    # 소켓 만들기
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:     # AF_INET : ip / SOCK_STREAM : tcp 통신
        sock.settimeout(5)
        sock.connect((ip, port))   # 소켓 = ip + port
        print(f"[2] TCP 연결 성공!  : 3-way Handshake 방식")     # 비행기 하늘길이 열림
        show_socket_info(sock)
        
        # request 객체 -> sock에 전달 (짐을 비행기에 싣기)
        request = build_http_request(host, path)     # 전송할 path 지정
        # sendall : 패킷을 만들어서 전송하는 메서드
        sock.sendall(request)    # request 전송 (짐 부치기)(모든 데이터를 보낼 때까지, 반복 전송)
        # 패킷 = 데이터 + IP 헤더 + TCP 헤더 + MAC 헤더
        
        # tcp 헤더 : port 번호 + sequence 번호
            
        # 서버 응답 받을 준비
        chunks = []
        while True:
            data = sock.recv(BUFFER_SIZE)   # 지정한 BUFFER_SIZE만큼 데이터 수신
            if not data:
                break
            chunks.append(data)
            
        total = sum(len(c) for c in chunks)    # 전체 데이터 양 계산 (복원 로직)
        print(f"[4] 응답 수신   : {len(chunks)}개 조각, 총 {total} bytes")
        
        
    # 연결 종료
    # with 밖으로 가면, 자동 종료
    # FIN 플래그 리턴 -> 연결 종료
    # FIN 플래그 = timeout
    print(f"[5] 연결 종료   : with 블록을 벗어나면 close()")
    return b"".join(chunks).decode("utf-8", errors="replace")

# 응답은 한번에 전송 x -> 패킷 단위로 점진적으로 전송
            
            
# 한글 : 3바이트(초성-중성-종성)
# 영어 : 1바이트

            
def main() -> None:
    host = sys.argv[1] if len(sys.argv) > 1 else "google.com"
    print(f"=== {host}:{HTTP_PORT} 에 직접 HTTP 요청 보내기 ===")
    try:
        response = fetch(host)
    except NotImplementedError as e:
        print(f"[미완성] {e}")
        return
    except socket.gaierror:
        print("[오류] DNS 조회 실패: 도메인 이름이나 인터넷 연결을 확인하세요.")
        return
    except (socket.timeout, ConnectionError, OSError) as e:
        print(f"[오류] 연결 실패: {e}")
        return

    # 응답 = 헤더 + 빈 줄 + 본문
    header, _, body = response.partition("\r\n\r\n")
    print("\n--- 응답 헤더 ---")
    print(header)
    print(f"\n--- 본문 앞부분 (전체 {len(body)}자) ---")
    print(body[:300])


if __name__ == "__main__":
    main()
