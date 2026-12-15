# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="Pydantic 예제",
    description="Pydantic 모델로 요청 바디를 검증하는 예제 API",
    version="0.1.0",
)

class Item(BaseModel):
    name: str                          # 필수
    description: Optional[str] = None  # 선택, 기본값 None
    price: float                       # 필수
    tax: float = 0.1                   # 선택, 기본값 0.1

# 간단한 메모리 저장소 (서버를 재시작하면 초기화됨)
items_db: dict[int, Item] = {}
next_id = 1

# post 메서드
@app.post("/items/", status_code=201)
async def create_item(item: Item):
    global next_id
    item_id = next_id
    items_db[item_id] = item
    next_id += 1
    return {"id": item_id, "item": item.model_dump()}


# get 메서드
@app.get("/items/")
async def list_items():
    return {id_: i.model_dump() for id_, i in items_db.items()}


# get 메서드
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"id": item_id, "item": items_db[item_id].model_dump()}


# put 메서드
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    items_db[item_id] = item  # 전체 교체
    return {"id": item_id, "item": item.model_dump()}



# delete 메서드
@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
    return {"message": f"Item {item_id} deleted"}

# 실행: uvicorn main:app --reload