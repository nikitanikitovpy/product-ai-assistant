# database.py
from sqlalchemy import create_engine, Column, Integer, String, JSON, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import sqlite3

# SQLite база данных
SQLALCHEMY_DATABASE_URL = "sqlite:///./products.db"

# Создаем engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Сессия базы данных
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()


# Модель товара
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    brand = Column(String)
    model = Column(String)
    category = Column(String)
    specifications = Column(JSON)  # Храним характеристики как JSON
    confidence = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    source_text = Column(String)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "brand": self.brand,
            "model": self.model,
            "category": self.category,
            "specifications": self.specifications,
            "confidence": self.confidence,
            "created_at": self.created_at.isoformat(),
            "source_text": self.source_text
        }


# Создаем таблицы
def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ База данных инициализирована")


# Dependency для получения сессии БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Функции для работы с БД
def save_product(db, product_data):
    """Сохраняет товар в базу данных"""
    product = Product(
        name=product_data["name"],
        brand=product_data["brand"],
        model=product_data["model"],
        category=product_data["category"],
        specifications=product_data["specifications"],
        confidence=int(product_data["confidence"] * 100),
        source_text=product_data.get("source_text", "")
    )

    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_all_products(db):
    """Получает все товары из базы"""
    return db.query(Product).order_by(Product.created_at.desc()).all()


def get_product_by_id(db, product_id):
    """Получает товар по ID"""
    return db.query(Product).filter(Product.id == product_id).first()


def search_products(db, query):
    """Ищет товары по названию"""
    return db.query(Product).filter(Product.name.ilike(f"%{query}%")).all()