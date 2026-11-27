import os
from typing import List
from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Field, Session, create_engine, select

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "todo.db")

# Создание директории для базы данных, если её нет
os.makedirs(DB_DIR, exist_ok=True)

# Создание движка SQLAlchemy для подключения к SQLite
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

# Модель таблицы задач в базе данных
class Item(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    description: str | None = None
    completed: bool = False

# Схема для создания новой задачи
class ItemCreate(SQLModel):
    title: str
    description: str | None = None
    completed: bool = False

# Схема для обновления задачи
class ItemUpdate(SQLModel):
    title: str | None = None
    description: str | None = None
    completed: bool | None = None

# Инициализация FastAPI приложения
app = FastAPI(title="ToDo Service")

# Создание таблиц в базе данных, если их нет
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

# Эндпоинт для создания новой задачи
@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate):
    item = Item.model_validate(payload)
    with Session(engine) as session:
        session.add(item)
        session.commit()
        session.refresh(item)
    return item

# Эндпоинт для получения списка всех задач
@app.get("/items", response_model=List[Item])
def list_items():
    with Session(engine) as session:
        return session.exec(select(Item)).all()

# Эндпоинт для получения задачи по её идентификатору
@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    with Session(engine) as session:
        item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

# Эндпоинт для обновления существующей задачи
@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate):
    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(item, key, value)
        session.add(item)
        session.commit()
        session.refresh(item)
    return item

# Эндпоинт для удаления задачи по идентификатору
@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        session.delete(item)
        session.commit()
    return None