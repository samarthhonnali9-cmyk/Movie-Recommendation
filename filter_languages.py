import pandas as pd

# Load the dataset
df = pd.read_csv('data/tmdb_5000_movies.csv')

print(f"Original dataset: {len(df)} movies")
print(f"Languages: {df['original_language'].value_counts()}")

# Filter to only keep 5 languages
allowed_languages = ['en', 'hi', 'kn', 'te', 'ta']
df_filtered = df[df['original_language'].isin(allowed_languages)]

print(f"\nFiltered dataset: {len(df_filtered)} movies")
print(f"Languages kept: {df_filtered['original_language'].value_counts()}")

# Save the filtered dataset
df_filtered.to_csv('data/tmdb_5000_movies.csv', index=False)
print("\n✓ Saved filtered dataset to data/tmdb_5000_movies.csv")
