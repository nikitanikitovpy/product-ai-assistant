# simple_server.py
import os

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Dict, Any
import re
import json
from database.database import init_db, get_db, save_product, get_all_products, get_product_by_id, search_products
from datetime import datetime

app = FastAPI(title="Product AI Assistant")

# Инициализация базы данных
init_db()
# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Создаем папки если их нет
os.makedirs("templates", exist_ok=True)

# Загружаем HTML шаблон
def load_html_template():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/", response_class=HTMLResponse)
def read_root():
    return load_html_template()

@app.get("/test")
def test():
    return {"status": "ok", "message": "Тест успешен"}

# Добавьте сюда ваш класс SimpleProductAnalyzer и endpoint /analyze-product
# [вставьте код SimpleProductAnalyzer и /analyze-product из предыдущих версий]

class SimpleProductAnalyzer:
    def __init__(self):
        self.brand_keywords = {
            'apple': ['apple', 'iphone', 'ipad', 'macbook', 'mac'],
            'samsung': ['samsung', 'galaxy'],
            'xiaomi': ['xiaomi', 'redmi', 'poco'],
            'huawei': ['huawei', 'honor'],
            'asus': ['asus', 'rog', 'zenfone'],
            'lenovo': ['lenovo', 'thinkpad'],
            'digma': ['digma'],
            'sony': ['sony', 'xperia'],
            'nokia': ['nokia'],
            'google': ['google', 'pixel']
        }

        self.category_keywords = {
            'Смартфоны': ['iphone', 'samsung', 'xiaomi', 'huawei', 'смартфон', 'phone', 'pixel'],
            'Ноутбуки': ['ноутбук', 'laptop', 'macbook', 'asus', 'lenovo', 'thinkpad'],
            'Телевизоры': ['телевизор', 'tv', 'телек', 'oled', 'qled'],
            'Наушники': ['наушники', 'headphones', 'airpods', 'galaxy buds'],
            'Планшеты': ['планшет', 'tablet', 'ipad'],
            'Фотоаппараты': ['фотоаппарат', 'camera', 'canon', 'nikon'],
            'Игровые консоли': ['playstation', 'xbox', 'nintendo', 'приставка']
        }

    def analyze_product_name(self, product_name: str) -> Dict[str, Any]:
        """Анализирует название товара и извлекает характеристики"""
        result = {
            "name": product_name,
            "brand": self._detect_brand(product_name),
            "model": self._extract_model(product_name),
            "specifications": self._extract_specs(product_name),
            "category": self._detect_category(product_name),
            "confidence": 0.9
        }

        return result

    def _detect_brand(self, text: str) -> str:
        """Определяет бренд по ключевым словам"""
        text_lower = text.lower()
        for brand, keywords in self.brand_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return brand.title()
        return "Unknown"

    def _detect_category(self, text: str) -> str:
        """Определяет категорию товара"""
        text_lower = text.lower()
        for category, keywords in self.category_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return category
        return "Другое"

    def _extract_specs(self, text: str) -> Dict[str, str]:
        """Извлекает характеристики из текста"""
        specs = {}
        text_lower = text.lower()

        # Память (GB/ГБ)
        storage_match = re.search(r'(\d+)\s*(GB|ГБ|TB|ТБ)', text_lower)
        if storage_match:
            specs['storage'] = f"{storage_match.group(1)}{storage_match.group(2)}"

        # ОЗУ
        ram_match = re.search(r'(\d+)\s*(GB|ГБ)\s*(ОЗУ|RAM|оперативной)', text_lower)
        if not ram_match:
            ram_match = re.search(r'(\d+)GB', text_lower)
        if ram_match:
            specs['ram'] = f"{ram_match.group(1)}GB"

        # Цвет
        colors = ['black', 'white', 'blue', 'red', 'green', 'silver', 'gold',
                  'черный', 'белый', 'синий', 'красный', 'зеленый', 'золотой',
                  'midnight', 'space gray', 'graphite']
        for color in colors:
            if color in text_lower:
                specs['color'] = color
                break

        # Диагональ экрана
        screen_match = re.search(r'(\d+\.?\d*)\s*("|дюйм|inch)', text_lower)
        if screen_match:
            specs['screen_size'] = f"{screen_match.group(1)}\""

        # Процессор
        cpu_match = re.search(r'(i[3579]-\d+[A-Z]*|Ryzen\s*[3579]\s*\d+[A-Z]*)', text, re.IGNORECASE)
        if cpu_match:
            specs['processor'] = cpu_match.group(0)

        return specs

    def _extract_model(self, text: str) -> str:
        """Извлекает модель товара"""
        # Паттерны для разных брендов
        patterns = [
            r'(iPhone[\s\dA-Za-z\+]+)',  # iPhone 13 Pro Max
            r'(Galaxy[\s\w\d]+)',  # Galaxy S23 Ultra
            r'(Redmi[\s\w\d]+)',  # Redmi Note 12
            r'(ROG[\s\w\d]+)',  # ROG Strix G15
            r'(ThinkPad[\s\w\d]+)',  # ThinkPad X1
            r'(Xperia[\s\w\d]+)',  # Xperia 1
            r'(Pixel[\s\w\d]+)',  # Pixel 8 Pro
            r'([A-Z][a-z]+[\s\-]?[\dA-Za-z\+]+)'  # Общий паттерн
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)

        return "Unknown"


# Инициализируем анализатор
analyzer = SimpleProductAnalyzer()


@app.get("/")
async def root():
    return {"message": "Product AI Assistant API"}


# Обновляем endpoint для анализа товаров
@app.post("/analyze-product")
async def analyze_product(
        product_data: dict,
        db: Session = Depends(get_db)
):
    try:
        product_name = product_data.get("name", "").strip()
        if not product_name:
            raise HTTPException(status_code=400, detail="Product name is required")

        # Анализируем товар
        result = analyzer.analyze_product_name(product_name)

        # Сохраняем в базу данных
        saved_product = save_product(db, {
            **result,
            "source_text": product_name
        })

        return {
            "success": True,
            "data": {
                **result,
                "id": saved_product.id,
                "created_at": saved_product.created_at.isoformat()
            },
            "message": "Product analyzed and saved successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Добавляем новые endpoints для работы с БД
@app.get("/products")
async def get_products(db: Session = Depends(get_db)):
    """Получить все товары из базы"""
    products = get_all_products(db)
    return {
        "success": True,
        "data": [product.to_dict() for product in products],
        "count": len(products)
    }


@app.get("/products/{product_id}")
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Получить товар по ID"""
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return {
        "success": True,
        "data": product.to_dict()
    }


@app.get("/products/search/{query}")
async def search_products_endpoint(query: str, db: Session = Depends(get_db)):
    """Поиск товаров по названию"""
    products = search_products(db, query)
    return {
        "success": True,
        "data": [product.to_dict() for product in products],
        "count": len(products)
    }


@app.delete("/products/{product_id}")
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Удалить товар"""
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()

    return {
        "success": True,
        "message": f"Product {product_id} deleted"
    }

if __name__ == "__main__":
    print("🚀 Запускаем сервер на http://localhost:8000")
    print("🌐 Откройте в браузере: http://localhost:8000/")
    print("🛑 Для остановки нажмите Ctrl+C")
    import uvicorn
    uvicorn.run("simple_server:app", host="0.0.0.0", port=8000, reload=True)