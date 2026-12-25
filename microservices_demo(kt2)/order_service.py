import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="Order Service")

USER_SERVICE_URL = "http://127.0.0.1:8001"
orders_db: Dict[int, dict] = {}
current_order_id = 1

class OrderCreate(BaseModel):
    user_id: int
    item: str
    amount: float

@app.post("/orders", status_code=201)
async def create_order(order: OrderCreate):
    global current_order_id
    
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            response = await client.get(f"{USER_SERVICE_URL}/users/{order.user_id}")
        except httpx.RequestError:
            raise HTTPException(
                status_code=503, 
                detail="Сервис управления пользователями недоступен"
            )

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Указанный пользователь не существует")
    elif response.status_code != 200:
        raise HTTPException(status_code=502, detail="Ошибка при обращении к сервису пользователей")

    user_data = response.json()

    new_order = {
        "order_id": current_order_id,
        "item": order.item,
        "amount": order.amount,
        "user": user_data
    }
    orders_db[current_order_id] = new_order
    current_order_id += 1
    return new_order

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    return orders_db[order_id]
