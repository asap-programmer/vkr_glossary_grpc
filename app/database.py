"""
Конфигурация базы данных SQLite с SQLAlchemy
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Путь к базе данных
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

DATABASE_URL = f"sqlite:///{os.path.join(DATA_DIR, 'glossary.db')}"

# Создание engine и session
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Необходимо для SQLite
    echo=False  # Установите True для отладки SQL запросов
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Создает и возвращает сессию базы данных"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
