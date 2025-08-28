# app.py
from flask import Flask, render_template, request, jsonify
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import json
import os
from datetime import datetime

app = Flask(__name__)


class ProductPredictor:
    def __init__(self, model_path='./product-model'):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"🖥️  Using device: {self.device}")

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
            self.model.to(self.device)
            self.model.eval()

            # Загружаем mapping брендов
            with open(f'{model_path}/brand_mapping.json', 'r', encoding='utf-8') as f:
                self.brand_mapping = json.load(f)
            self.id_to_brand = {v: k for k, v in self.brand_mapping.items()}

            print("✅ Model loaded successfully!")

        except Exception as e:
            print(f"❌ Error loading model: {e}")
            self.model = None

    def predict(self, product_text, confidence_threshold=0.6):
        if not self.model:
            return {"error": "Model not loaded"}

        try:
            # Нормализация текста
            product_text = product_text.strip()

            # Токенизация
            inputs = self.tokenizer(
                product_text,
                return_tensors="pt",
                truncation=True,
                padding=True,
                max_length=128
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            # Предсказание
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
                predicted_class = torch.argmax(predictions, dim=1).item()
                confidence = predictions[0][predicted_class].item()

            # Получаем бренд
            original_brand = self.id_to_brand.get(predicted_class, f"Class_{predicted_class}")

            # Применяем порог уверенности
            if confidence < confidence_threshold:
                final_brand = "Unknown"
            else:
                final_brand = original_brand

            # Топ-3 предсказания
            top3_confidences, top3_indices = torch.topk(predictions[0], 3)
            top_predictions = []

            for i, (conf, idx) in enumerate(zip(top3_confidences, top3_indices)):
                brand = self.id_to_brand.get(idx.item(), f"Class_{idx.item()}")
                top_predictions.append({
                    "brand": brand,
                    "confidence": conf.item(),
                    "rank": i + 1
                })

            return {
                "brand": final_brand,
                "original_brand": original_brand,
                "confidence": confidence,
                "confidence_threshold": confidence_threshold,
                "is_above_threshold": confidence >= confidence_threshold,
                "top_predictions": top_predictions,
                "all_classes": len(self.brand_mapping)
            }

        except Exception as e:
            return {"error": str(e)}
# Инициализация predictor
predictor = ProductPredictor()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        product_text = data.get('product_text', '').strip()

        if not product_text:
            return jsonify({"error": "Please enter product name"})

        # Делаем предсказание
        result = predictor.predict(product_text)

        if 'error' in result:
            return jsonify(result)

        # Формируем красивый ответ
        response = {
            "success": True,
            "product": product_text,
            "prediction": result,
            "timestamp": datetime.now().isoformat()
        }

        return jsonify(response)

    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"})


@app.route('/health')
def health():
    return jsonify({"status": "healthy", "model_loaded": predictor.model is not None})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)