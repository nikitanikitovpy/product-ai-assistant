# fix_json_file.py
import json
import os
from datetime import datetime


def fix_jsonl_file(filename):
    """Исправляет проблемы с JSONL файлом"""
    print(f"🔧 Исправляю файл: {filename}")

    fixed_lines = []
    error_count = 0

    with open(f'data/raw/{filename}', 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue

            try:
                # Пробуем распарсить JSON
                data = json.loads(line)
                fixed_lines.append(line)
            except json.JSONDecodeError as e:
                print(f"❌ Ошибка в строке {i}: {e}")
                error_count += 1

                # Попробуем починить строку
                try:
                    # Убираем лишние запятые в конце
                    if line.endswith(','):
                        line = line[:-1]

                    # Проверяем баланс скобок
                    if line.count('{') != line.count('}'):
                        print(f"   Несбалансированные скобки в строке {i}")
                        continue

                    data = json.loads(line)
                    fixed_lines.append(line)
                    print(f"   ✅ Строка {i} исправлена")
                except:
                    print(f"   ❌ Не удалось исправить строку {i}")
                    continue

    # Сохраняем исправленный файл
    if error_count > 0:
        backup_name = filename.replace('.jsonl', f'_backup_{datetime.now().strftime("%H%M%S")}.jsonl')
        os.rename(f'data/raw/{filename}', f'data/raw/{backup_name}')
        print(f"📦 Резервная копия: {backup_name}")

        with open(f'data/raw/{filename}', 'w', encoding='utf-8') as f:
            for line in fixed_lines:
                f.write(line + '\n')

        print(f"✅ Файл исправлен! Ошибок: {error_count}")
    else:
        print("✅ Файл в порядке, ошибок не найдено")


def check_all_files():
    """Проверяет все JSONL файлы"""
    data_files = [f for f in os.listdir('data/raw') if f.endswith('.jsonl')]

    if not data_files:
        print("❌ Нет JSONL файлов в data/raw/")
        return

    for file in data_files:
        fix_jsonl_file(file)


if __name__ == "__main__":
    check_all_files()