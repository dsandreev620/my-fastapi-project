import os
import hashlib
import base64
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import SQLModel, Field, Session, create_engine, select

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "shorturl.db")

# Создание директории для базы данных, если её нет
os.makedirs(DB_DIR, exist_ok=True)

# Создание движка SQLAlchemy для подключения к SQLite
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

# Модель таблицы ссылок в базе данных
class UrlEntry(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    short_id: str = Field(index=True, unique=True)
    full_url: str

# Схема запроса для сокращения ссылки
class ShortenRequest(SQLModel):
    url: str

# Схема ответа при создании короткой ссылки
class ShortenResponse(SQLModel):
    short_id: str
    full_url: str

# Схема ответа для статистики по ссылке
class StatsResponse(SQLModel):
    short_id: str
    full_url: str

# Инициализация FastAPI приложения
app = FastAPI(title="Short URL Service")

# Функция генерации короткого идентификатора из полного URL
def make_short_id(url: str) -> str:
    digest = hashlib.sha256(url.encode()).digest()
    return base64.urlsafe_b64encode(digest).decode()[:8]

# Создание таблиц в базе данных, если их нет
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

# Эндпоинт для создания короткой ссылки
@app.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten(payload: ShortenRequest):
    short_id = make_short_id(payload.url)
    with Session(engine) as session:
        existing = session.exec(
            select(UrlEntry).where(UrlEntry.short_id == short_id)
        ).first()
        if existing:
            return ShortenResponse(short_id=existing.short_id, full_url=existing.full_url)
        entry = UrlEntry(short_id=short_id, full_url=payload.url)
        session.add(entry)
        session.commit()
        session.refresh(entry)
    return ShortenResponse(short_id=entry.short_id, full_url=entry.full_url)

# Эндпоинт для получения информации о ссылке
@app.get("/stats/{short_id}", response_model=StatsResponse)
def stats(short_id: str):
    with Session(engine) as session:
        entry = session.exec(
            select(UrlEntry).where(UrlEntry.short_id == short_id)
        ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return StatsResponse(short_id=entry.short_id, full_url=entry.full_url)

# Эндпоинт для редиректа по короткому идентификатору
@app.get("/{short_id}")
def redirect_to_full(short_id: str):
    with Session(engine) as session:
        entry = session.exec(
            select(UrlEntry).where(UrlEntry.short_id == short_id)
        ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return RedirectResponse(url=entry.full_url, status_code=307)