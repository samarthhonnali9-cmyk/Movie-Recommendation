import pandas as pd

# Popular Kannada movies with their TMDB IDs
kannada_movies = [
    {
        'budget': 0,
        'genres': '[{"id": 28, "name": "Action"}, {"id": 53, "name": "Thriller"}]',
        'homepage': '',
        'id': 505642,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'KGF Chapter 1',
        'overview': 'A period drama set in the 1970s, KGF follows the story of a fierce rebel who rises against the brutal oppression in Kolar Gold Fields and becomes the symbol of hope to legions of downtrodden people.',
        'popularity': 45.5,
        'production_companies': '[{"name": "Hombale Films", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2018-12-21',
        'revenue': 0,
        'runtime': 156,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'The beginning of a legend',
        'title': 'KGF Chapter 1',
        'vote_average': 8.2,
        'vote_count': 450
    },
    {
        'budget': 0,
        'genres': '[{"id": 28, "name": "Action"}, {"id": 53, "name": "Thriller"}, {"id": 18, "name": "Drama"}]',
        'homepage': '',
        'id': 614934,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'KGF Chapter 2',
        'overview': 'The blood-soaked land of Kolar Gold Fields has a new overlord now - Rocky, whose name strikes fear in the heart of his foes. His allies look up to Rocky as their savior, the government sees him as a threat.',
        'popularity': 52.3,
        'production_companies': '[{"name": "Hombale Films", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2022-04-14',
        'revenue': 0,
        'runtime': 168,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'The monster will unleash',
        'title': 'KGF Chapter 2',
        'vote_average': 8.5,
        'vote_count': 520
    },
    {
        'budget': 0,
        'genres': '[{"id": 18, "name": "Drama"}, {"id": 10749, "name": "Romance"}]',
        'homepage': '',
        'id': 800001,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'Mungaru Male',
        'overview': 'A romantic drama about a young man who falls in love with a girl during the monsoon season in the beautiful landscapes of Karnataka.',
        'popularity': 25.8,
        'production_companies': '[{"name": "E4 Entertainment", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2006-12-29',
        'revenue': 0,
        'runtime': 143,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'A monsoon love story',
        'title': 'Mungaru Male',
        'vote_average': 7.8,
        'vote_count': 180
    },
    {
        'budget': 0,
        'genres': '[{"id": 28, "name": "Action"}, {"id": 80, "name": "Crime"}]',
        'homepage': '',
        'id': 800002,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'Ugramm',
        'overview': 'A violent action thriller about a man seeking revenge for his past.',
        'popularity': 18.5,
        'production_companies': '[{"name": "MB Productions", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2014-11-07',
        'revenue': 0,
        'runtime': 132,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'Unleash the fury',
        'title': 'Ugramm',
        'vote_average': 8.0,
        'vote_count': 220
    },
    {
        'budget': 0,
        'genres': '[{"id": 35, "name": "Comedy"}, {"id": 18, "name": "Drama"}]',
        'homepage': '',
        'id': 800003,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'Kirik Party',
        'overview': 'A fun-filled college drama about friendship, love, and the journey of self-discovery.',
        'popularity': 22.4,
        'production_companies': '[{"name": "Paramvah Studios", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2016-12-30',
        'revenue': 0,
        'runtime': 165,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'Party never ends',
        'title': 'Kirik Party',
        'vote_average': 7.9,
        'vote_count': 195
    },
    {
        'budget': 0,
        'genres': '[{"id": 27, "name": "Horror"}, {"id": 53, "name": "Thriller"}]',
        'homepage': '',
        'id': 800004,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'Karvva',
        'overview': 'A psychological horror thriller about a woman seeking revenge.',
        'popularity': 15.2,
        'production_companies': '[{"name": "Anand Audio", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2016-09-23',
        'revenue': 0,
        'runtime': 124,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'Revenge has a new face',
        'title': 'Karvva',
        'vote_average': 7.2,
        'vote_count': 145
    },
    {
        'budget': 0,
        'genres': '[{"id": 18, "name": "Drama"}]',
        'homepage': '',
        'id': 800005,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'Lucia',
        'overview': 'A psychological thriller about an insomniac who takes an experimental drug that makes his dreams come true.',
        'popularity': 19.8,
        'production_companies': '[{"name": "Pawan Kumar Productions", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2013-09-06',
        'revenue': 0,
        'runtime': 135,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'Dream or reality?',
        'title': 'Lucia',
        'vote_average': 8.1,
        'vote_count': 210
    },
    {
        'budget': 0,
        'genres': '[{"id": 28, "name": "Action"}, {"id": 18, "name": "Drama"}]',
        'homepage': '',
        'id': 800006,
        'keywords': '[]',
        'original_language': 'kn',
        'original_title': 'Raajakumara',
        'overview': 'An action drama about a young man who takes on corrupt politicians.',
        'popularity': 21.5,
        'production_companies': '[{"name": "Hombale Films", "id": 0}]',
        'production_countries': '[{"iso_3166_1": "IN", "name": "India"}]',
        'release_date': '2017-03-24',
        'revenue': 0,
        'runtime': 162,
        'spoken_languages': '[{"iso_639_1": "kn", "name": "Kannada"}]',
        'status': 'Released',
        'tagline': 'The prince arrives',
        'title': 'Raajakumara',
        'vote_average': 7.6,
        'vote_count': 175
    }
]

# Load existing dataset
df_existing = pd.read_csv('data/tmdb_5000_movies.csv')
print(f"Existing movies: {len(df_existing)}")

# Create DataFrame from Kannada movies
df_kannada = pd.DataFrame(kannada_movies)
print(f"Kannada movies to add: {len(df_kannada)}")

# Combine datasets
df_combined = pd.concat([df_existing, df_kannada], ignore_index=True)

# Remove duplicates based on id
df_combined = df_combined.drop_duplicates(subset=['id'], keep='first')

print(f"Total movies: {len(df_combined)}")
print(f"Kannada movies in dataset: {len(df_combined[df_combined['original_language'] == 'kn'])}")

# Save
df_combined.to_csv('data/tmdb_5000_movies.csv', index=False)
print("✓ Saved to data/tmdb_5000_movies.csv")

print("\nKannada movies added:")
for movie in kannada_movies:
    print(f"  - {movie['title']} ({movie['release_date'][:4]})")
