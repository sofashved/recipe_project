import requests
from bs4 import BeautifulSoup
import time

SITEMAPS = [
    "https://www.allrecipes.com/sitemap_1.xml",
    "https://www.allrecipes.com/sitemap_2.xml",
    "https://www.allrecipes.com/sitemap_3.xml",
    "https://www.allrecipes.com/sitemap_4.xml",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
}

all_recipe_urls = []

for sitemap_url in SITEMAPS:
    print(f"Читаем: {sitemap_url}")
    try:
        resp = requests.get(sitemap_url, headers=HEADERS, timeout=30)
        soup = BeautifulSoup(resp.content, "xml")
        urls = soup.find_all("loc")
        
        for url in urls:
            link = url.text.strip()
            # Берём только формат /recipe/ЧИСЛО/название/
            if "/recipe/" in link:
                all_recipe_urls.append(link)
        
        print(f"  Найдено рецептов пока: {len(all_recipe_urls)}")
        time.sleep(2)  # пауза между запросами
        
    except Exception as e:
        print(f"  Ошибка: {e}")

print(f"\nВсего рецептов найдено: {len(all_recipe_urls)}")

# Сохраняем в файл
with open("recipe_urls.txt", "w") as f:
    for url in all_recipe_urls:
        f.write(url + "\n")

print("Сохранено в recipe_urls.txt")