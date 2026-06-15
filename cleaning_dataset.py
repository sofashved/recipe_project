import pandas as pd

df = pd.read_csv('recipes_old.csv')
df = df.drop(columns=['has_intro', 'has_video', 'has_user_photos', 'has_numbered_steps', 'intro_subheading_count'])
df.to_csv('recipes.csv', index=False)