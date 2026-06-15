import requests
from bs4 import BeautifulSoup
import re
import csv
import time
import random
import os
from parser_allrecipes import parse_one_recipe

# ---- Настройки ----
INPUT_FILE = 'recipe_urls.txt'
OUTPUT_FILE = 'recipes.csv'
MIN_REVIEWS = 10
TARGET_COUNT = 10000
CHECKPOINT_EVERY = 100
SLEEP_MIN = 1.5
SLEEP_MAX = 3.5

# ---- Поля CSV ----
FIELDNAMES = [
    'url', 'title', 'rating', 'review_count',
    'ingredient_count', 'step_count', 'has_numbered_steps',
    'has_step_photos', 'step_photo_count', 'has_timing',
    'has_intro', 'intro_word_count', 'intro_subheading_count',
    'total_word_count', 'has_video', 'user_photo_count',
    'has_user_photos', 'has_tested_by'
    # steps_text и intro_text НЕ сохраняем — они нужны только для подсчёта
]

# ---- Читаем URL ----
with open(INPUT_FILE, 'r') as f:
    all_urls = [line.strip() for line in f if line.strip()]

print(f"Всего URL загружено: {len(all_urls)}")

# Перемешиваем для случайной выборки
random.seed(42)
random.shuffle(all_urls)

# ---- Проверяем: есть ли уже собранные данные ----
already_collected = set()
if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            already_collected.add(row['url'])
    print(f"Уже собрано: {len(already_collected)} рецептов, продолжаем...")
else:
    print("Начинаем с нуля...")

# ---- Основной цикл ----
collected = len(already_collected)
attempted = 0
skipped_few_reviews = 0
skipped_errors = 0

# Открываем файл на дозапись
write_mode = 'a' if os.path.exists(OUTPUT_FILE) else 'w'
csvfile = open(OUTPUT_FILE, write_mode, newline='', encoding='utf-8')
writer = csv.DictWriter(csvfile, fieldnames=FIELDNAMES)

if write_mode == 'w':
    writer.writeheader()

try:
    for url in all_urls:

        # Уже достигли цели?
        if collected >= TARGET_COUNT:
            print(f"\nЦель достигнута: {collected} рецептов!")
            break

        # Уже парсили этот URL?
        if url in already_collected:
            continue

        attempted += 1

        try:
            data = parse_one_recipe(url)

            # Фильтр: минимум 10 отзывов
            if data['review_count'] is None or data['review_count'] < MIN_REVIEWS:
                skipped_few_reviews += 1
                time.sleep(random.uniform(SLEEP_MIN, SLEEP_MAX))
                continue

            # Убираем текстовые поля перед сохранением
            row = {k: data[k] for k in FIELDNAMES}
            writer.writerow(row)
            csvfile.flush()  # Записываем сразу на диск

            collected += 1
            already_collected.add(url)

            # Прогресс
            if collected % CHECKPOINT_EVERY == 0:
                print(f"[{collected}/{TARGET_COUNT}] собрано | "
                      f"попыток: {attempted} | "
                      f"мало отзывов: {skipped_few_reviews} | "
                      f"ошибок: {skipped_errors}")

        except Exception as e:
            skipped_errors += 1
            print(f"  Ошибка на {url}: {e}")

        time.sleep(random.uniform(SLEEP_MIN, SLEEP_MAX))

finally:
    csvfile.close()
    print(f"\n--- Итог ---")
    print(f"Собрано рецептов: {collected}")
    print(f"Попыток всего: {attempted}")
    print(f"Пропущено (мало отзывов): {skipped_few_reviews}")
    print(f"Пропущено (ошибки): {skipped_errors}")
    print(f"Данные в файле: {OUTPUT_FILE}")