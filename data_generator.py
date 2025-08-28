# data_generator.py
import json
import random
from datetime import datetime
import os


class ProductDataGenerator:
    def __init__(self):
        self.brands = {
            'Apple': ['iPhone', 'iPad', 'MacBook', 'Apple Watch', 'AirPods'],
            'Samsung': ['Galaxy S', 'Galaxy Note', 'Galaxy Z', 'Galaxy A', 'Galaxy Tab'],
            'Xiaomi': ['Redmi Note', 'Mi', 'Poco', 'Black Shark', 'Redmi'],
            'Google': ['Pixel', 'Pixel Fold', 'Pixel Tablet'],
            'Huawei': ['P', 'Mate', 'Nova', 'Honor'],
            'Asus': ['ROG Phone', 'Zenfone', 'ROG Strix'],
            'Sony': ['Xperia', 'Xperia Pro'],
            'Lenovo': ['ThinkPad', 'Legion', 'Yoga'],
            'Unknown': ['Various', 'Generic', 'Unbranded']
        }

        self.models = {
            'iPhone': ['13', '14', '15', 'SE', 'Pro', 'Pro Max', 'Plus'],
            'Galaxy S': ['21', '22', '23', 'Ultra', 'FE', '+'],
            'Redmi Note': ['10', '11', '12', 'Pro', 'Pro+', 'T Pro'],
            'Pixel': ['6', '7', '8', 'a', 'Pro', 'Fold'],
            'P': ['40', '50', '60', 'Pro', 'Lite'],
            'ROG Phone': ['5', '6', '7', 'Ultimate', 'D Ultimate']
        }

        self.colors = [
            'Black', 'White', 'Blue', 'Red', 'Green', 'Purple', 'Silver', 'Gold',
            'Gray', 'Pink', 'Midnight', 'Starlight', 'Graphite', 'Sierra Blue',
            'Alpine Green', 'Deep Purple', 'Gold', 'Silver', 'Space Black',
            'Phantom Black', 'Burgundy', 'Green', 'Lavender', 'Cream', 'Graphite'
        ]

        self.storages = ['64GB', '128GB', '256GB', '512GB', '1TB']
        self.rams = ['4GB', '6GB', '8GB', '12GB', '16GB', '18GB']
        self.categories = ['Смартфоны', 'Ноутбуки', 'Планшеты', 'Наушники',
                           'Часы', 'Телевизоры', 'Фотоаппараты', 'Игровые консоли']

    def generate_product(self):
        """Генерация одного продукта"""
        brand = random.choice(list(self.brands.keys()))
        model_line = random.choice(self.brands[brand])

        if model_line in self.models:
            model_num = random.choice(self.models[model_line])
            model = f"{model_line} {model_num}"
        else:
            model = model_line

        # Генерация характеристик
        has_storage = random.random() > 0.2
        has_ram = random.random() > 0.3
        has_color = random.random() > 0.1

        specifications = {}
        if has_storage:
            specifications['storage'] = random.choice(self.storages)
        if has_ram:
            specifications['ram'] = random.choice(self.rams)
        if has_color:
            specifications['color'] = random.choice(self.colors).lower()

        # Создание input текста
        input_parts = [brand, model]
        if has_storage:
            input_parts.append(specifications['storage'])
        if has_color:
            input_parts.append(specifications['color'])

        input_text = " ".join(input_parts)

        # Определение категории
        if 'Phone' in model or 'iPhone' in model or 'Galaxy' in model:
            category = 'Смартфоны'
        elif 'Pad' in model or 'Tab' in model:
            category = 'Планшеты'
        elif 'Book' in model or 'Mac' in model:
            category = 'Ноутбуки'
        elif 'Watch' in model or 'Band' in model:
            category = 'Часы'
        elif 'Pods' in model or 'Buds' in model:
            category = 'Наушники'
        else:
            category = random.choice(self.categories)

        return {
            "input": input_text,
            "output": {
                "name": input_text,
                "brand": brand,
                "model": model,
                "specifications": specifications,
                "category": category,
                "confidence": round(random.uniform(0.85, 0.95), 2)
            },
            "source": "generated_dataset",
            "timestamp": datetime.now().isoformat(),
            "verified": random.random() > 0.3
        }

    def generate_to_file(self, filename, num_samples=1000):
        """Генерация данных и запись в файл"""
        print(f"🔄 Генерация {num_samples} примеров...")

        # Создаем папку если не существует
        os.makedirs('data/raw', exist_ok=True)

        filepath = f'data/raw/{filename}'

        with open(filepath, 'w', encoding='utf-8') as f:
            for i in range(num_samples):
                if i % 100 == 0:
                    print(f"📊 Сгенерировано: {i}/{num_samples}")

                product = self.generate_product()
                f.write(json.dumps(product, ensure_ascii=False) + '\n')

        print(f"✅ Данные сохранены в: {filepath}")
        print(f"📁 Размер файла: {os.path.getsize(filepath) / 1024 / 1024:.2f} MB")

    def add_to_existing_file(self, num_samples=500):
        """Добавление данных в существующий файл"""
        data_files = [f for f in os.listdir('data/raw') if f.endswith('.jsonl')]

        if not data_files:
            print("❌ Нет существующих файлов! Создаю новый...")
            self.generate_to_file(f"generated_{num_samples}_examples_{datetime.now().strftime('%Y%m%d_%H%M')}.jsonl",
                                  num_samples)
            return

        latest_file = max(data_files, key=lambda x: os.path.getctime(f'data/raw/{x}'))
        filepath = f'data/raw/{latest_file}'

        print(f"📁 Добавляю в файл: {latest_file}")

        with open(filepath, 'a', encoding='utf-8') as f:
            for i in range(num_samples):
                if i % 100 == 0:
                    print(f"📊 Добавлено: {i}/{num_samples}")

                product = self.generate_product()
                f.write(json.dumps(product, ensure_ascii=False) + '\n')

        print(f"✅ Добавлено {num_samples} примеров в: {filepath}")
        print(f"📁 Новый размер файла: {os.path.getsize(filepath) / 1024 / 1024:.2f} MB")


# Быстрый запуск
if __name__ == "__main__":
    generator = ProductDataGenerator()

    print("🚀 ГЕНЕРАТОР ДАННЫХ ДЛЯ ОБУЧЕНИЯ")
    print("=" * 40)

    while True:
        print("\nВыберите действие:")
        print("1. Создать новый файл с данными")
        print("2. Добавить данные в существующий файл")
        print("3. Выход")

        choice = input("Ваш выбор (1-3): ").strip()

        if choice == '1':
            try:
                num_samples = int(input("Количество примеров (100-10000): ") or "1000")
                num_samples = max(100, min(10000, num_samples))
                filename = f"generated_{num_samples}_examples_{datetime.now().strftime('%Y%m%d_%H%M')}.jsonl"
                generator.generate_to_file(filename, num_samples)
            except ValueError:
                print("❌ Введите число!")

        elif choice == '2':
            try:
                num_samples = int(input("Количество примеров для добавления (10-5000): ") or "500")
                num_samples = max(10, min(5000, num_samples))
                generator.add_to_existing_file(num_samples)
            except ValueError:
                print("❌ Введите число!")

        elif choice == '3':
            print("👋 До свидания!")
            break

        else:
            print("❌ Неверный выбор!")