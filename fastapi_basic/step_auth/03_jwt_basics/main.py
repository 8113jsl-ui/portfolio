# =====================================================================
#  [인증 03] JWT 구조와 검증 — 서버 없이 함수로 
# =====================================================================
#  📚 TODO 1 → 5 순서로 작성
#  ▶ 실행 : python main.py
#  ✅ 채점 : pytest -v        (10개 모두 PASSED)
#  📦 설치 : pip install pyjwt   (import 이름은 jwt)
# =====================================================================
import base64
import json
from datetime import datetime, timedelta, timezone

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError


# SECRET_KEY : 서버의 마스터키
SECRET_KEY = "practice-secret-key-0123456789abcdef"   # 32바이트 이상
ALGORITHM = "HS256"


def create_token(data: dict, expires_delta: timedelta = timedelta(minutes=30), key: str = SECRET_KEY) -> str:
    # TODO 1:
    #   ① payload = data.copy()          ← 원본 dict를 바꾸지 않기 (채점 항목!)
    #   ② now = datetime.now(timezone.utc)
    #   ③ payload에 "iat": now, "exp": now + expires_delta 추가
    #   ④ return jwt.encode(payload, key, algorithm=ALGORITHM)
    
    payload = data.copy()  # payload에 인증할 데이터를 그대로 복사
    now = datetime.now(timezone.utc)
    payload.update({"iat": now, "exp": now + expires_delta})   # dict.update()
    return jwt.encode(payload, key, algorithm=ALGORITHM)



# 검증: 디코딩으로 사용자의 인증 정보를 -> 서버에서 검증
def decode_token(token: str) -> dict:
    # TODO 2: jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    #   ※ algorithms=[…] 를 빼면 DecodeError
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])   # 알고리즘이 여러 개일 수 있으니, 리스트에 담아 전달 -> [ALGORITHM]



def b64url_decode(part: str) -> dict:
    """(완성본 제공) JWT 한 부분 디코딩 — base64url은 끝의 '='를 생략하므로 채워 줌"""
    padded = part + "=" * (-len(part) % 4)
    return json.loads(base64.urlsafe_b64decode(padded))


def split_token(token: str) -> dict:
    # TODO 3: token.split(".")로 세 부분을 나눠
    #   {"header": b64url_decode(…), "payload": b64url_decode(…), "signature": 세번째 그대로}
    
    
    # aaaa.bbbb.cccc -> aaaa, bbbb, cccc
    header, payload, signature = token.split(".") 
    return {"header": b64url_decode(header), "payload": b64url_decode(payload), "signature": signature}  # 시그니처는 복호화 하지 않음 


def check_token(token: str) -> str:
    # TODO 4: decode_token을 try로 감싸
    #   성공 → "valid"
    #   except ExpiredSignatureError → "expired"     ← 하위 예외를 먼저!
    #   except InvalidTokenError     → "invalid"
    try:
        decode_token(token)
        return "valid"
    except ExpiredSignatureError:
        return "expired"
    except InvalidTokenError:
        return "invalid"



# 리프레시 토큰 : 기존 토큰이 expired돼서, 새로 발급한 토큰


def tamper_payload(token: str, **changes) -> str:
    """(완성본 제공) 서명은 그대로 두고 payload만 바꾼 위조 토큰"""
    header, payload, signature = token.split(".")
    data = b64url_decode(payload)
    data.update(changes)
    new_payload = base64.urlsafe_b64encode(json.dumps(data).encode()).decode().rstrip("=")
    return f"{header}.{new_payload}.{signature}"






if __name__ == "__main__":
    # TODO 5: 아래 주석을 풀고 실행해 결과를 관찰하세요
    token = create_token({"sub": "alice", "role": "user"})
    print("[1] 토큰\n ", token, "\n")
    parts = split_token(token)
    print("[2] 세 부분으로 쪼개기 (비밀 키 없이 읽힘!)")
    print("  header   :", parts["header"])
    print("  payload  :", parts["payload"])
    print("  signature:", parts["signature"][:20], "…\n")
    print("[3] 검증")
    print("  정상 토큰          :", check_token(token))
    print("  만료된 토큰        :", check_token(create_token({"sub": "alice"}, timedelta(seconds=-1))))
    print("  role을 admin으로 위조:", check_token(tamper_payload(token, role="admin")))
    print("  다른 키로 서명     :", check_token(create_token({"sub": "alice"}, key="another-secret-key-0123456789abcdef")))              # invalid

# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) payload가 누구에게나 보인다면, JWT에 넣으면 안 되는 정보는?     
#        답: 시그니처 데이터 / 마스터 키(비밀 키) / 주민등록번호 등 민감한 개인정보

#   2) role을 admin으로 바꾼 위조 토큰이 거부되는 이유는?       
#        답: payload를 바꾸면 서버가 SECRET_KEY로 다시 계산한 서명과 
#            토큰에 붙은 기존 서명이 달라져 InvalidSignatureError가 나기 때문입니다. 
#            공격자는 SECRET_KEY를 몰라서 바뀐 payload에 맞는 서명을 새로 만들 수 없습니다.

#   3) except InvalidTokenError를 ExpiredSignatureError보다 위에 쓰면 어떻게 될까?
    """  [3] 검증
    정상 토큰          : valid
    만료된 토큰        : invalid
    role을 admin으로 위조: invalid
    다른 키로 서명     : invalid 
    
    PyJWT의 예외는 이렇게 상속됩니다.
    Exception
    └─ PyJWTError
        └─ InvalidTokenError            ← 부모
            ├─ ExpiredSignatureError    ← 자식 (만료)
            ├─ DecodeError
            │   └─ InvalidSignatureError  (서명 불일치)
            └─ ...
    ExpiredSignatureError는 InvalidTokenError의 자식입니다. 
    파이썬은 except를 위에서부터 차례로 검사하고, 처음 일치하는 곳에서 멈춥니다. 
    자식 예외는 부모 타입으로도 잡히므로 except InvalidTokenError에서 이미 오류로 잡힙니다.
    
    따라서 만료된 토큰이 expired로 나와야 함에도, 이미 Invalid로 예외처리가 되어 Invalid로 나옵니다.
    """
# ---------------------------------------------------------------------
