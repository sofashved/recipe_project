import requests
from bs4 import BeautifulSoup
import re

def parse_one_recipe(url):

    # ---- 1. Загружаем страницу ----
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')

    # ---- 2. Заголовок ----
    title_tag = soup.find('h1', class_='article-heading')
    title = title_tag.get_text(strip=True) if title_tag else None

    # ---- 3. Рейтинг ----
    rating_tag = soup.find('div', id='mm-recipes-review-bar__rating_1-0')
    rating_text = rating_tag.get_text(strip=True) if rating_tag else None
    try:
        rating = float(rating_text)
    except:
        rating = None

    # ---- 4. Число отзывов ----
    reviews_tag = soup.find('div', id='mm-recipes-review-bar__comment-count_1-0')
    reviews_text = reviews_tag.get_text(strip=True) if reviews_tag else None
    try:
        numbers = re.findall(r'\d+', reviews_text)
        review_count = int(''.join(numbers))
    except:
        review_count = None

    # ---- 5. Ингредиенты ----
    ingredients_list = soup.find('ul', class_='mm-recipes-structured-ingredients__list')
    if ingredients_list:
        ingredients = ingredients_list.find_all('li')
        ingredient_count = len(ingredients)
    else:
        ingredient_count = 0

    # ---- 6. Шаги (инструкция) ----
    steps_div = soup.find('div', id='mm-recipes-steps_1-0')
    if steps_div:
        ol_tag = steps_div.find('ol')
        if ol_tag:
            steps = ol_tag.find_all('li', recursive=False)
            step_count = len(steps)
            has_numbered_steps = 1
            steps_text = ' '.join([li.get_text(strip=True) for li in steps])
            figures_in_steps = ol_tag.find_all('figure')
            step_photo_count = len(figures_in_steps)
            has_step_photos = 1 if step_photo_count > 0 else 0
        else:
            step_count = 0
            has_numbered_steps = 0
            steps_text = ''
            step_photo_count = 0
            has_step_photos = 0
    else:
        step_count = 0
        has_numbered_steps = 0
        steps_text = ''
        step_photo_count = 0
        has_step_photos = 0

    # ---- 7. Есть ли тайминги в шагах ----
    timing_pattern = r'\d+\s*(minutes?|mins?|hours?|hrs?)'
    has_timing = 1 if re.search(timing_pattern, steps_text, re.IGNORECASE) else 0

    # ---- 8. Интро (есть не у всех рецептов) ----
    intro_div = soup.find('div', id='mm-recipes-intro__content_1-0')
    if intro_div:
        has_intro = 1
        intro_text = intro_div.get_text(strip=True)
        intro_word_count = len(intro_text.split())
        intro_subheadings = intro_div.find_all('h2')
        intro_subheading_count = len(intro_subheadings)
    else:
        has_intro = 0
        intro_text = ''
        intro_word_count = 0
        intro_subheading_count = 0

    # ---- 9. Общий текст ----
    total_text = steps_text + ' ' + intro_text
    total_word_count = len(total_text.split())

    # ---- 10. Фотографии пользователей ----
    photo_ribbon = soup.find('div', id='article__photo-ribbon_1-0')
    if photo_ribbon:
        # число хранится в классе: "total-photos4923"
        classes = photo_ribbon.get('class', [])
        user_photo_count = 0
        for cls in classes:
            if cls.startswith('total-photos'):
                try:
                    user_photo_count = int(cls.replace('total-photos', ''))
                except:
                    user_photo_count = 0
        has_user_photos = 1 if user_photo_count > 0 else 0
    else:
        user_photo_count = 0
        has_user_photos = 0

    # ---- 11. Видео ----
    video_container = soup.find('div', id='article__primary-video-container_1-0')
    has_video = 1 if video_container else 0
    # ---- 12. Отметка "Tested by Allrecipes" ----
    tested_by_tag = soup.find('div', class_='mntl-bylines__group--recipe_tester')
    has_tested_by = 1 if tested_by_tag else 0

    # ---- 13. Собираем всё в словарь ----
    result = {
        'url': url,
        'title': title,
        'rating': rating,
        'review_count': review_count,
        'ingredient_count': ingredient_count,
        'step_count': step_count,
        'has_numbered_steps': has_numbered_steps,
        'has_step_photos': has_step_photos,
        'step_photo_count': step_photo_count,
        'has_timing': has_timing,
        'has_intro': has_intro,
        'intro_word_count': intro_word_count,
        'intro_subheading_count': intro_subheading_count,
        'total_word_count': total_word_count,
        'has_video': has_video,
        'user_photo_count': user_photo_count,
        'has_user_photos': has_user_photos,
        'steps_text': steps_text,
        'intro_text': intro_text,
        'has_tested_by': has_tested_by,
    }

    return result


# ---- Тест ----
if __name__ == '__main__':
    test_url = 'https://www.allrecipes.com/recipe/10813/best-chocolate-chip-cookies/'
    data = parse_one_recipe(test_url)

    for key, value in data.items():
        if key not in ['steps_text', 'intro_text']:
            print(f'{key}: {value}')