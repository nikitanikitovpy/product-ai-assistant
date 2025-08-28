# start_immediately.py
from simple_server import analyzer
import json
import os
from datetime import datetime

# Создаем папки
os.makedirs("data/raw", exist_ok=True)

# 50 готовых примеров для СРАЗУ старта
ready_examples = [
    # 📱 Смартфоны (20 примеров)
    "iPhone 13 128GB Midnight", "Samsung Galaxy S23 Ultra 512GB Black",
    "Xiaomi Redmi Note 12 8GB/256GB Blue", "Google Pixel 8 Pro 128GB",
    "Huawei P60 Pro 512GB", "Nothing Phone 2 12GB/256GB",
    "Nokia G42 5G 6GB/128GB", "Realme GT Neo 5 16GB/1TB",
    "OnePlus 11 5G 256GB", "Oppo Find X6 Pro", "Vivo X90 Pro",
    "Honor Magic 5 Pro", "Motorola Edge 40 Pro", "ZTE Nubia Z50",
    "ASUS ROG Phone 7", "Sony Xperia 1 V", "CAT S75", "Black Shark 5 Pro",
    "Tecno Phantom X2", "Infinix Zero Ultra",

    # 💻 Ноутбуки (15 примеров)
    "MacBook Air M2 2023 512GB", "MacBook Pro 16 M2 Max 2TB",
    "ASUS ROG Strix G15 1TB RAM 16GB", "Lenovo ThinkPad X1 Carbon",
    "Dell XPS 13 9315", "HP Spectre x360 13.5", "Acer Nitro 5 RTX 4060",
    "MSI Katana 15 B13VFK-463RU", "Huawei MateBook D 16",
    "Xiaomi RedmiBook Pro 15", "Samsung Galaxy Book3 Ultra",
    "Razer Blade 15 2023", "Microsoft Surface Laptop 5",
    "LG Gram 17 2023", "Framework Laptop 13",

    # 🎧 Техника (15 примеров)
    "Apple AirPods Pro 2", "Samsung Galaxy Buds2 Pro",
    "Sony WH-1000XM5", "Apple Watch Series 9 45mm",
    "Samsung Galaxy Watch 6 Classic", "Xiaomi Mi Band 8",
    "iPad Pro 11 M2 256GB", "Samsung Galaxy Tab S9 Ultra",
    "PlayStation 5 Digital Edition", "Xbox Series X 1TB",
    "Nintendo Switch OLED", "LG OLED C3 55\"",
    "Samsung QN90C 65\"", "Canon EOS R6 Mark II",
    "Sony Alpha A7 IV"
]

print("🚀 ЗАГРУЖАЮ 50 ГОТОВЫХ ПРИМЕРОВ...")
print("=" * 50)

examples = []
success_count = 0

for product_name in ready_examples:
    try:
        # Анализируем каждый товар
        analysis = analyzer.analyze_product_name(product_name)

        example = {
            "input": product_name,
            "output": analysis,
            "source": "ready_dataset",
            "timestamp": datetime.now().isoformat(),
            "verified": True
        }
        examples.append(example)
        success_count += 1

        print(f"✅ {product_name}")

    except Exception as e:
        print(f"❌ Ошибка с {product_name}: {e}")

# Сохраняем в файл
filename = f"data/raw/ready_50_examples_{datetime.now().strftime('%Y%m%d_%H%M')}.jsonl"
with open(filename, "w", encoding="utf-8") as f:
    for example in examples:
        f.write(json.dumps(example, ensure_ascii=False) + "\n")

print("=" * 50)
print(f"🎉 ГОТОВО! Сохранено {success_count}/50 примеров")
print(f"📁 Файл: {filename}")

# Статистика
brands = set(ex['output']['brand'] for ex in examples)
categories = set(ex['output']['category'] for ex in examples)

print(f"🏷️ Уникальных брендов: {len(brands)}")
print(f"📂 Уникальных категорий: {len(categories)}")
print("\n🎯 Теперь можно начинать обучение модели!")