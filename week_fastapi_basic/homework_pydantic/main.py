# =================================================================
# =================================================================
###################################################################
# 과제 1. 메모 등록 API 만들기
###################################################################
from typing import Optional
from pydantic import BaseModel
from fastapi import FastAPI


# FastAPI 웹 애플리케이션 객체 생성
app = FastAPI()


# 메모 모델 생성
class Memo(BaseModel):
    title: str
    content: str
    is_important: Optional[bool] = None


# POST 메서드
@app.post("/memos/")
def create_memo(data: Memo):
    return {"memo": data}





# =================================================================
# =================================================================
###################################################################
# 과제 2. 회원가입 API - 비밀번호는 돌려주지 않기
###################################################################

# UserSignup 모델 생성
class UserSignup(BaseModel):
    username: str
    email: str
    password: str
    age: int
    marketing_agree: Optional[bool] = False



# POST 메서드
@app.post("/users/signup")
def user_signup(user: UserSignup):
    return {
        "message": f"{user.username}님, 가입을 환영합니다!",
        "user": {"username": user.username, "email": user.email, "age": user.age, "marketing_agree": user.marketing_agree}
    }






# =================================================================
# =================================================================
###################################################################
# 과제 3. 쇼핑몰 주문 금액 계산 API
###################################################################

class Order(BaseModel):
    product_name: str
    price: float
    quantity: int
    coupon_code: Optional[str] = None
    


# POST 메서드
@app.post("/orders/")
def calc_orders(order: Order):
    total_price = order.price * order.quantity
    if order.coupon_code == "WELCOME10":
        discount = total_price * 0.1
    else:
        discount = 0
    final_price = total_price - discount
    return {"product_name": order.product_name, "quantity": order.quantity, "total_price": total_price, "discount": discount, "final_price": final_price}





# =================================================================
# =================================================================
###################################################################
# 과제 4. 메모 수정 API (경로 매개변수 + 요청 바디)
###################################################################

class MemoUpdate(Memo):
    pass



# PUT 메서드
@app.put("/memos/{memo_id}")
def memo_update(memo_id: int, data: MemoUpdate):
    return {"memo_id": memo_id, "updated_memo": data}





# =================================================================
# =================================================================
###################################################################
# 과제 5. 할 일(To-Do) 관리 API - 등록 · 목록 · 상세 조회
###################################################################

class Todo(BaseModel):
    task: str
    priority: Optional[int] = 3
    done: Optional[bool] = False
    

# 저장할 리스트 (DB 역할)
todo_db = []



# POST 메서드
@app.post("/todos/")
def add_todo(todo: Todo):
    todo_db.append(todo)
    return {"todo_id": len(todo_db) - 1, "todo": todo}
            # 리스트 길이는 1씩 증가하니까
            #   원소 1개일 때 -> len(todo_db)-1 = 0
            #   원소 2개일 때 -> len(todo_db)-1 = 1
            #   원소 3개일 때 -> len(todo_db)-1 = 2
            #   원소 4개일 때 -> len(todo_db)-1 = 3
            #   ...


# GET 메서드 (쿼리 파라미터)
@app.get("/todos/")
def show_list(skip: int = 0, limit: int = 10):
    return {"total": len(todo_db), "todos": todo_db[skip: skip + limit]}



# GET 메서드 (경로 파라미터)
@app.get("/todos/{todo_id}")
def show_detail(todo_id: int):
    if 0 <= todo_id < len(todo_db):
        return {"todo_id": todo_id, "todo": todo_db[todo_id]}
    return {"error": f"{todo_id}번 할 일이 없습니다."}