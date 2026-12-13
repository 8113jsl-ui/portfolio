"""
[LAB 3] 나만의 메시지 규칙(프로토콜) 만들기
=====================================================================
왜 필요한가?
  TCP 는 '스트림(물줄기)' 입니다. 보낸 횟수와 받는 횟수가 같지 않습니다.
      send("안녕")  send("하세요")      →  recv() 한 번에  "안녕하세요"  가 올 수도,
                                            "안" / "녕하세요" 로 나뉘어 올 수도 있습니다.
  그래서 '메시지가 어디서 끝나는지' 표시하는 규칙을 우리가 정해야 합니다.

방법 1) 구분자 방식 : 메시지 끝에 줄바꿈 \\n 을 붙인다.            → send_line / LineReader
방법 2) 길이 헤더   : 앞 4바이트에 본문 길이를 적고 그만큼 읽는다.   → send_msg / recv_msg

이 파일은 command_server.py / command_client.py 가 import 해서 사용합니다.
=====================================================================
"""
import socket
import struct

ENCODING = "utf-8"
HEADER = struct.Struct("!I")    # ! = 네트워크 바이트 순서(빅엔디안), I = 4바이트 부호 없는 정수
                                # "길이 헤더 방식"

# ------------------------------------------------------------------
# 방법 1. 줄바꿈(\n) 구분자
# ------------------------------------------------------------------
def send_line(sock: socket.socket, text: str) -> None:
    """
    [STEP 1] text 끝에 "\\n" 을 붙이고 bytes 로 바꿔 sendall 합니다.
    주의: text 안에 이미 줄바꿈이 있으면 메시지가 쪼개지므로 공백으로 바꿔 줍니다.
    """
    # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
    clean = text.replace("\n", " ")
    sock.sendall((clean + "\n").encode(ENCODING))
    raise NotImplementedError("STEP 1: (text + '\\n').encode() 를 sendall")


class LineReader:
    """
    소켓에서 '한 줄씩' 꺼내 주는 도우미. (헬퍼 클래스)
    recv() 로 받은 조각을 self.buffer 에 쌓아 두고, \\n 이 나올 때마다 한 줄을 잘라 줍니다.
    """

    def __init__(self, sock: socket.socket, bufsize: int = 1024):
        self.sock = sock
        self.bufsize = bufsize
        self.buffer = b""       # 아직 처리하지 않은 bytes 가 쌓이는 곳

    def read_line(self) -> str | None:
        """
        [STEP 2] 한 줄(\\n 앞까지)을 str 로 return 합니다. 상대가 연결을 끊었으면 None.

          while b"\\n" not in self.buffer:
              data = self.sock.recv(self.bufsize)
              if not data:          # 연결 종료
                  return None
              self.buffer += data
          line, self.buffer = self.buffer.split(b"\\n", 1)   # 첫 \\n 기준으로 둘로 자르기
          return line.decode(ENCODING).rstrip("\\r")
        """
        # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
        while b"\\n" not in self.buffer:
            data = self.sock.recv(self.bufsize)   # self.bufsize = 1024바이트  /  1024바이트만큼 쌓일 때까지, blocking 처리 (쌓일 때까지는 다음 코드를 실행하지 않음)
            if not data:          # 연결 종료
                return None
            self.buffer += data   # 1024바이트만큼 buffer에 쌓겠다
        line, self.buffer = self.buffer.split(b"\\n", 1)   # 첫 \\n 기준으로 둘로 자르기 / 남은 버퍼를 자르지 않고, 다음 호출 때 사용하겠다 (문맥 유지를 위해) -----> !!!매우 중요!!!
        return line.decode(ENCODING).rstrip("\\r")    # 오른쪽 \r만 잘라내고, line을 utf-8(ENCODING)으로 디코딩
        
        """ 
        [b"ECHO 안녕", b"TIME\nCA"], [b"L\nCALC"] -> CA 는 buffer에 남기고, 다음 line과 이어붙이겠다.        
        """
        
        raise NotImplementedError("STEP 2: 버퍼에 \\n 이 생길 때까지 recv 후 한 줄 잘라 return")


# ------------------------------------------------------------------
# 방법 2. 길이 헤더 (도전 과제)
# ------------------------------------------------------------------
def send_msg(sock: socket.socket, text: str) -> None:
    """
    [STEP 3-도전] [4바이트 길이][본문] 형태로 보냅니다.
        body = text.encode(ENCODING)
        sock.sendall(HEADER.pack(len(body)) + body)
    """
    # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
    body = text.encode(ENCODING)                      # 문자열 -> bytes (길이는 '글자 수'가 아니라 '바이트 수'로 재야 함)
    sock.sendall(HEADER.pack(len(body)) + body)       # [4바이트 길이] + [본문] 을 한 번에 전송
    raise NotImplementedError("STEP 3: 길이 헤더 + 본문 전송")


def recv_exact(sock: socket.socket, n: int) -> bytes | None:
    """
    [STEP 4-도전] 정확히 n 바이트를 받을 때까지 recv 를 반복합니다. 중간에 끊기면 None.
        buf = b""
        while len(buf) < n:
            chunk = sock.recv(n - len(buf))
            if not chunk: return None
            buf += chunk
        return buf
    """
    # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))    # n바이트까지만 수신 (n바이트 이상은 잘라냄)
        if not chunk: return None
        buf += chunk
    return buf                                         # 정확히 n바이트가 모였을 때만 반환
    raise NotImplementedError("STEP 4: n 바이트를 채울 때까지 recv 반복")


def recv_msg(sock: socket.socket) -> str | None:
    """
    [STEP 5-도전] 헤더 4바이트로 길이를 알아낸 뒤, 그 길이만큼 본문을 읽어 str 로 return.
        header = recv_exact(sock, HEADER.size)
        (length,) = HEADER.unpack(header)
        body = recv_exact(sock, length)
    """
    # ===== TODO: 이 부분을 완성하세요 (위 설명의 순서를 따라가세요) =====
    header = recv_exact(sock, HEADER.size)            # 1) 먼저 헤더 4바이트를 정확히 읽는다
    if header is None:                                #    헤더를 읽다가 연결이 끊김 -> None
        return None
    (length,) = HEADER.unpack(header)                 # 2) 헤더에서 본문 길이를 꺼낸다 (튜플이라 (length,) 로 받음)
    body = recv_exact(sock, length)                   # 3) 그 길이만큼만 본문을 읽는다
    if body is None:                                  #    본문을 읽다가 연결이 끊김 -> None
        return None
    return body.decode(ENCODING)                      # 4) bytes -> str 로 변환해서 return
    raise NotImplementedError("STEP 5: 헤더 → 길이 → 본문")
