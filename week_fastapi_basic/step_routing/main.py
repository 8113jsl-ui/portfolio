from fastapi import FastAPI, Query
from typing import List, Dict   # typing 라이브러리에서 List, Dict 모듈 제공


app = FastAPI()



# 기본 엔드포인트 (루트)
@app.get('/')
def read_root():
    return {"message": "Hello, FastAPI"}



# 경로 파라미터
@app.get('/items/{item_id}')    # 복수 개 경로 파라미터 방식
def read_item(item_id):
    return {"item_id": item_id}



# 복수 경로 파라미터
@app.get('/users/{user_id}/items/{item_name}')    # 복수 개 경로 파라미터 방식
def read_user_item(user_id, item_name):
    return {"user_id": user_id, "item_name": item_name}


# {item_id} : URL의 특정 부분을 변수로서 동적 처리했다
# /items/{item_id} : URL의 일부

# /items/1      /items/2  : 둘은 다른 item
# 경로 파라미터 {item_id}는 식별자이다.
# 따라서 /1, /2 -> 고유값

# 경로 매개변수는 기본적으로 str이다. -> int로 캐스팅해줘야 한다


# /users/123 : user_id 123인 user 조회
# /users/123/items/footbar : 사용자(샵 주인) id = 123 & item_id = foobar 조회 (RESTful 방식)
# RESTful 방식인 이유 : 자원의 경로, 식별자를 이용해서, 해당 위치를 조회하는 방식 






# # 쿼리 파라미터
# @app.get('/items/')    # /items/ : select * (모든 item을 조회)
# def read_items(skip = 0, limit = 10):   # skip = {page}, limit = {count} 와 같이 만들 수도 있다
#     return {"skip": skip, "limit": limit}




#######################
### 2. 고급 타입 힌트 ###
#######################

# List 데이터 타입을 쿼리 매개변수로 받는 라우트 예제
@app.get("/items/")
def read_items(q: List[int] = Query([])):   # 빈 리스트를 기본값으로 설정
    return {"q": q}


# Dict 데이터 타입을 요청 바디로 받는 라우트 예제
@app.post("/items/")
def create_item(item: Dict):
    return {"name": item.get("name"), "price": item.get("price")}



@app.put("/items/{name}")
def update_item(name: str, item: Dict):
    return {"name": name, "updated_price": item.get("price")}



@app.delete("/items/{name}")
def delete_item(name: str):
    return {"message": f"Item {name} has been deleted"}