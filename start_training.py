# start_training_fixed.py
import json
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer
)
import os
import random


def load_training_data():
    """Загружаем данные"""
    examples = []
    data_files = [f for f in os.listdir('data/raw') if f.endswith('.jsonl')]

    if not data_files:
        print("❌ Нет файлов с данными! Сначала запустите start_immediately.py")
        return None

    latest_file = max(data_files, key=lambda x: os.path.getctime(f'data/raw/{x}'))
    print(f"📁 Используем файл: {latest_file}")

    with open(f'data/raw/{latest_file}', 'r', encoding='utf-8') as f:
        for line in f:
            examples.append(json.loads(line))

    print(f"📊 Загружено примеров: {len(examples)}")
    return examples


def prepare_data(examples):
    """Подготавливаем данные"""
    texts = []
    labels = []
    brand_mapping = {}

    for example in examples:
        texts.append(example['input'])
        brand = example['output']['brand']

        if brand not in brand_mapping:
            brand_mapping[brand] = len(brand_mapping)

        labels.append(brand_mapping[brand])

    print(f"🏷️ Уникальные бренды: {list(brand_mapping.keys())}")
    return texts, labels, brand_mapping


def simple_train_test_split(texts, labels, test_size=0.2):
    """Простое разделение данных"""
    combined = list(zip(texts, labels))
    random.shuffle(combined)
    texts, labels = zip(*combined)

    split_idx = int(len(texts) * (1 - test_size))
    return texts[:split_idx], texts[split_idx:], labels[:split_idx], labels[split_idx:]


def train_simple_model():
    """Исправленная функция обучения"""
    print("🚀 ЗАПУСК ОБУЧЕНИЯ МОДЕЛИ")
    print("=" * 50)

    # Загрузка данных
    examples = load_training_data()
    if not examples:
        return

    # Подготовка данных
    texts, labels, brand_mapping = prepare_data(examples)

    # Разделение на train/test
    train_texts, test_texts, train_labels, test_labels = simple_train_test_split(
        texts, labels, test_size=0.2
    )

    print(f"📈 Train: {len(train_texts)}, Test: {len(test_texts)}")

    # Загрузка модели и токенизатора
    model_name = "cointegrated/rubert-tiny"
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    # Токенизация
    train_encodings = tokenizer(train_texts, truncation=True, padding=True, max_length=128)
    test_encodings = tokenizer(test_texts, truncation=True, padding=True, max_length=128)

    # Создание Dataset
    class ProductDataset(torch.utils.data.Dataset):
        def __init__(self, encodings, labels):
            self.encodings = encodings
            self.labels = labels

        def __getitem__(self, idx):
            item = {
                'input_ids': torch.tensor(self.encodings['input_ids'][idx]),
                'attention_mask': torch.tensor(self.encodings['attention_mask'][idx]),
                'labels': torch.tensor(self.labels[idx])
            }
            return item

        def __len__(self):
            return len(self.labels)

    train_dataset = ProductDataset(train_encodings, train_labels)
    test_dataset = ProductDataset(test_encodings, test_labels)

    # Загрузка модели
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=len(brand_mapping)
    )

    # ИСПРАВЛЕННЫЕ ПАРАМЕТРЫ ОБУЧЕНИЯ
    training_args = TrainingArguments(
        output_dir='./results',
        num_train_epochs=30,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        warmup_steps=100,
        logging_dir='./logs',
        logging_steps=10,
        # Убраны проблемные параметры
        save_steps=500,
        eval_steps=500,
        save_total_limit=2,
    )

    # Обучение
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
    )

    print("🎯 НАЧИНАЕМ ОБУЧЕНИЕ...")
    print("Это займет 5-15 минут...")

    trainer.train()

    # Сохранение модели
    model.save_pretrained('./product-model')
    tokenizer.save_pretrained('./product-model')

    print("✅ МОДЕЛЬ ОБУЧЕНА И СОХРАНЕНА!")
    print("📁 Папка с моделью: ./product-model")

    # Простой тест
    print("\n🧪 ТЕСТИРУЕМ МОДЕЛЬ:")
    test_text = "iPhone 13 128GB Midnight"
    inputs = tokenizer(test_text, return_tensors="pt", truncation=True, padding=True)

    with torch.no_grad():
        outputs = model(**inputs)
        predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
        predicted_class = torch.argmax(predictions, dim=1).item()

    # Находим бренд по ID
    id_to_brand = {v: k for k, v in brand_mapping.items()}
    predicted_brand = id_to_brand[predicted_class]

    print(f"Ввод: {test_text}")
    print(f"Предсказание: {predicted_brand}")
    print(f"Уверенность: {predictions[0][predicted_class]:.2%}")


if __name__ == "__main__":
    train_simple_model()