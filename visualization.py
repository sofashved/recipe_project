import pandas as pd
import matplotlib.pyplot as plt

results_df = pd.read_csv('spearman_results.csv')

# Словарь с русскими названиями
labels_ru = {
    'intro_word_count': 'Кол-во слов во вступлении',
    'step_photo_count': 'Кол-во фото в инструкции',
    'has_step_photos': 'Наличие фото в инструкции',
    'total_word_count': 'Общее количество слов',
    'user_photo_count': 'Фото от пользователей',
    'step_count': 'Количество шагов в инструкции',
    'has_tested_by': 'Проверен редакцией',
    'ingredient_count': 'Количество ингредиентов',
    'has_timing': 'Наличие времени приготовления'
}

# Настройки для каждого графика
configs = [
    {
        'target': 'rating',
        'title': 'Корреляция признаков с рейтингом рецепта',
        'filename': 'spearman_rating.png'
    },
    {
        'target': 'review_count',
        'title': 'Корреляция признаков с количеством отзывов',
        'filename': 'spearman_reviews.png'
    }
]

for config in configs:
    # Фильтруем по нужному target и убираем незначимые
    df_plot = results_df[
        (results_df['target'] == config['target']) &
        (results_df['significant'] == '✅')
    ].copy()

    df_plot = df_plot.sort_values('spearman_r', ascending=True)
    df_plot['feature_ru'] = df_plot['feature'].map(labels_ru)

    fig, ax = plt.subplots(figsize=(10, 6))

    colors = ['#2ecc71' if x > 0 else '#e74c3c' for x in df_plot['spearman_r']]
    bars = ax.barh(df_plot['feature_ru'], df_plot['spearman_r'], color=colors)

    ax.set_xlabel("Коэффициент Спирмена (r)", fontsize=12)
    ax.set_title(config['title'], fontsize=14, fontweight='bold')
    ax.axvline(x=0, color='black', linewidth=0.8)

    for bar, val in zip(bars, df_plot['spearman_r']):
        offset = 0.005 if val >= 0 else -0.005
        ha = 'left' if val >= 0 else 'right'
        ax.text(val + offset, bar.get_y() + bar.get_height()/2,
                f'{val:.3f}', va='center', ha=ha, fontsize=10)

    plt.tight_layout()
    plt.savefig(config['filename'], dpi=150)
    plt.show()
    print(f"График сохранён: {config['filename']}")