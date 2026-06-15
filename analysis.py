import pandas as pd
from scipy import stats

df = pd.read_csv('recipes.csv')

features = [
    'ingredient_count',
    'step_count',
    'has_step_photos',
    'step_photo_count',
    'has_timing',
    'intro_word_count',
    'total_word_count',
    'user_photo_count',
    'has_tested_by'
]

targets = ['rating', 'review_count']
all_results = []

for target in targets:
    for feature in features:
        clean = df[[target, feature]].dropna()
        r, p = stats.spearmanr(clean[target], clean[feature])
        all_results.append({
            'target': target,
            'feature': feature,
            'spearman_r': round(r, 3),
            'p_value': round(p, 4),
            'significant': '✅' if p < 0.05 else '❌'
        })

results_df = pd.DataFrame(all_results)

print("=== Корреляция с рейтингом ===")
print(results_df[results_df['target'] == 'rating'].to_string(index=False))

print("\n=== Корреляция с количеством отзывов ===")
print(results_df[results_df['target'] == 'review_count'].to_string(index=False))

results_df.to_csv('spearman_results.csv', index=False)

results_df[results_df['target'] == 'rating'].to_csv('spearman_rating.csv', index=False)
results_df[results_df['target'] == 'review_count'].to_csv('spearman_reviews.csv', index=False)