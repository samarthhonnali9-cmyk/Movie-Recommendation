import requests
import pandas as pd
import time
from datetime import datetime

TMDB_API_KEY = "4625ddeab6ebadaacad40afb739d716b"

def fetch_movies_by_language(language_code, language_name, target_count=50, start_year=2020):
    """Fetch recent movies from TMDB for a specific language"""
    movies = []
    page = 1
    max_pages = 5  # Fetch up to 5 pages (50 movies max)
    
    print(f"\n{'='*60}")
    print(f"Fetching {target_count} {language_name} movies from {start_year}+")
    print(f"{'='*60}")
    
    while len(movies) < target_count and page <= max_pages:
        print(f"\nPage {page}...")
        
        # Discover movies by language, sorted by popularity (most popular first)
        url = (
            f"https://api.themoviedb.org/3/discover/movie"
            f"?api_key={TMDB_API_KEY}"
            f"&with_original_language={language_code}"
            f"&primary_release_date.gte={start_year}-01-01"
            f"&sort_by=popularity.desc"
            f"&vote_count.gte=5"
            f"&page={page}"
        )
        
        try:
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                print(f"  Error: Status code {response.status_code}")
                page += 1
                time.sleep(1)
                continue
                
            data = response.json()
            results = data.get('results', [])
            
            if not results:
                print("  No more results")
                break
            
            print(f"  Found {len(results)} movies")
            
            for movie in results:
                if len(movies) >= target_count:
                    break
                    
                movie_id = movie['id']
                
                # Get detailed info
                detail_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}"
                
                try:
                    detail_response = requests.get(detail_url, timeout=10)
                    
                    if detail_response.status_code != 200:
                        continue
                        
                    detail = detail_response.json()
                    
                    # Format data
                    genres = [{"id": g["id"], "name": g["name"]} for g in detail.get('genres', [])]
                    prod_companies = [{"name": c["name"], "id": c["id"]} for c in detail.get('production_companies', [])]
                    prod_countries = [{"iso_3166_1": c["iso_3166_1"], "name": c["name"]} for c in detail.get('production_countries', [])]
                    spoken_langs = [{"iso_639_1": l["iso_639_1"], "name": l["name"]} for l in detail.get('spoken_languages', [])]
                    
                    movie_data = {
                        'budget': detail.get('budget', 0),
                        'genres': str(genres),
                        'homepage': detail.get('homepage', ''),
                        'id': movie_id,
                        'keywords': '[]',
                        'original_language': language_code,
                        'original_title': detail.get('original_title', ''),
                        'overview': detail.get('overview', ''),
                        'popularity': detail.get('popularity', 0),
                        'production_companies': str(prod_companies),
                        'production_countries': str(prod_countries),
                        'release_date': detail.get('release_date', ''),
                        'revenue': detail.get('revenue', 0),
                        'runtime': detail.get('runtime', 0),
                        'spoken_languages': str(spoken_langs),
                        'status': detail.get('status', ''),
                        'tagline': detail.get('tagline', ''),
                        'title': detail.get('title', ''),
                        'vote_average': detail.get('vote_average', 0),
                        'vote_count': detail.get('vote_count', 0)
                    }
                    
                    movies.append(movie_data)
                    if len(movies) % 10 == 0:
                        print(f"  Progress: {len(movies)}/{target_count} movies")
                    
                    time.sleep(0.15)  # Faster rate limiting
                    
                except requests.exceptions.Timeout:
                    continue
                except Exception as e:
                    continue
                    
        except requests.exceptions.Timeout:
            print(f"  Timeout on page {page}")
            page += 1
            time.sleep(2)
            continue
        except Exception as e:
            print(f"  Error on page {page}: {e}")
            page += 1
            time.sleep(2)
            continue
        
        page += 1
        time.sleep(0.3)  # Faster rate limiting between pages
    
    print(f"\n✓ Fetched {len(movies)} {language_name} movies")
    return pd.DataFrame(movies)

if __name__ == "__main__":
    print("="*60)
    print("Fetching Recent Movies from TMDB (2020+)")
    print("="*60)
    
    # Fetch Kannada movies (50 popular movies from 2020+)
    kannada_df = fetch_movies_by_language('kn', 'Kannada', target_count=50, start_year=2020)
    
    # Fetch Hindi movies (50 popular movies from 2020+)
    hindi_df = fetch_movies_by_language('hi', 'Hindi', target_count=50, start_year=2020)
    
    print(f"\n{'='*60}")
    print("Summary")
    print(f"{'='*60}")
    print(f"Kannada movies fetched: {len(kannada_df)}")
    print(f"Hindi movies fetched: {len(hindi_df)}")
    print(f"Total new movies: {len(kannada_df) + len(hindi_df)}")
    
    # Load existing dataset
    try:
        existing_df = pd.read_csv('data/tmdb_5000_movies.csv')
        print(f"\nExisting movies: {len(existing_df)}")
        
        # Remove old Kannada and Hindi movies from 2020+
        existing_df = existing_df[
            ~((existing_df['original_language'].isin(['kn', 'hi'])) & 
              (pd.to_datetime(existing_df['release_date'], errors='coerce').dt.year >= 2020))
        ]
        print(f"After removing old 2020+ Kannada/Hindi: {len(existing_df)}")
        
        # Combine datasets
        combined_df = pd.concat([existing_df, kannada_df, hindi_df], ignore_index=True)
        
        # Remove duplicates based on movie id
        combined_df = combined_df.drop_duplicates(subset=['id'], keep='last')
        
        print(f"Total movies after merge: {len(combined_df)}")
        
        # Language breakdown
        print("\nLanguage breakdown:")
        print(combined_df['original_language'].value_counts())
        
        # Save to CSV
        combined_df.to_csv('data/tmdb_5000_movies.csv', index=False)
        print("\n✓ Saved to data/tmdb_5000_movies.csv")
        
        # Show top movies
        if len(kannada_df) > 0:
            print(f"\n{'='*60}")
            print("Top 10 Kannada Movies (2020+):")
            print(f"{'='*60}")
            top_kn = kannada_df.nlargest(10, 'vote_average')[['title', 'release_date', 'vote_average']]
            for idx, row in top_kn.iterrows():
                year = row['release_date'][:4] if row['release_date'] else 'N/A'
                print(f"  {row['title']} ({year}) - ⭐ {row['vote_average']:.1f}")
        
        if len(hindi_df) > 0:
            print(f"\n{'='*60}")
            print("Top 10 Hindi Movies (2020+):")
            print(f"{'='*60}")
            top_hi = hindi_df.nlargest(10, 'vote_average')[['title', 'release_date', 'vote_average']]
            for idx, row in top_hi.iterrows():
                year = row['release_date'][:4] if row['release_date'] else 'N/A'
                print(f"  {row['title']} ({year}) - ⭐ {row['vote_average']:.1f}")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        # Save as separate files
        kannada_df.to_csv('data/kannada_movies_2020.csv', index=False)
        hindi_df.to_csv('data/hindi_movies_2020.csv', index=False)
        print("✓ Saved to separate files")
