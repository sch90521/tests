from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="User Service")

users_db: Dict[int, dict] = {}
current_id = 1

class UserCreate(BaseModel):
    name: str
    email: str

class UserResponse(UserCreate):
    id: int

@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate):
    global current_id
    new_user = {"id": current_id, "name": user.name, "email": user.email}
    users_db[current_id] = new_user
    current_id += 1
    return new_user

@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return users_db[user_id]
