import pandas as pd

# Load the dataset
df = pd.read_csv('data/tmdb_5000_movies.csv')

print(f"Original dataset: {len(df)} movies")
print(f"English movies: {len(df[df['original_language'] == 'en'])}")

# Convert release_date to datetime
df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')

# Count English movies before 2000
old_english = df[(df['original_language'] == 'en') & (df['release_date'].dt.year < 2000)]
print(f"English movies before 2000: {len(old_english)}")

# Filter: Keep all non-English movies OR English movies from 2000 onwards
df_filtered = df[
    (df['original_language'] != 'en') | 
    (df['release_date'].dt.year >= 2000)
]

print(f"\nFiltered dataset: {len(df_filtered)} movies")
print(f"English movies (2000+): {len(df_filtered[df_filtered['original_language'] == 'en'])}")
print(f"Removed: {len(df) - len(df_filtered)} old English movies")

# Language breakdown
print("\nLanguage breakdown:")
print(df_filtered['original_language'].value_counts())

# Save the filtered dataset
df_filtered.to_csv('data/tmdb_5000_movies.csv', index=False)
print("\n✓ Saved filtered dataset to data/tmdb_5000_movies.csv")
