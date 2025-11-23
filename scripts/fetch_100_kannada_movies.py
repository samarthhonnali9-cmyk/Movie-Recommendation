import requests
import pandas as pd
import time
from datetime import datetime

TMDB_API_KEY = "4625ddeab6ebadaacad40afb739d716b"

def fetch_kannada_movies_batch(target_count=100):
    """Fetch latest Kannada movies with good ratings from TMDB"""
    movies = []
    page = 1
    max_pages = 20  # Fetch up to 20 pages to get 100+ movies
    
    print(f"Fetching top {target_count} Kannada movies from TMDB...")
    
    while len(movies) < target_count and page <= max_pages:
        print(f"\nFetching page {page}...")
        
        # Discover Kannada movies sorted by popularity
        url = (
            f"https://api.themoviedb.org/3/discover/movie"
            f"?api_key={TMDB_API_KEY}"
            f"&with_original_language=kn"
            f"&sort_by=popularity.desc"
            f"&vote_count.gte=1"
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
            
            print(f"  Found {len(results)} movies on this page")
            
            for movie in results:
                if len(movies) >= target_count:
                    break
                    
                movie_id = movie['id']
                
                # Get detailed info for each movie
                detail_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}"
                
                try:
                    detail_response = requests.get(detail_url, timeout=10)
                    
                    if detail_response.status_code != 200:
                        print(f"    Skipping movie {movie_id} - status {detail_response.status_code}")
                        continue
                        
                    detail = detail_response.json()
                    
                    # Format genres
                    genres = [{"id": g["id"], "name": g["name"]} for g in detail.get('genres', [])]
                    
                    # Format production companies
                    prod_companies = [{"name": c["name"], "id": c["id"]} for c in detail.get('production_companies', [])]
                    
                    # Format production countries
                    prod_countries = [{"iso_3166_1": c["iso_3166_1"], "name": c["name"]} for c in detail.get('production_countries', [])]
                    
                    # Format spoken languages
                    spoken_langs = [{"iso_639_1": l["iso_639_1"], "name": l["name"]} for l in detail.get('spoken_languages', [])]
                    
                    movie_data = {
                        'budget': detail.get('budget', 0),
                        'genres': str(genres),
                        'homepage': detail.get('homepage', ''),
                        'id': movie_id,
                        'keywords': '[]',
                        'original_language': 'kn',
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
                    print(f"    ✓ {len(movies)}: {movie_data['title']} ({movie_data['release_date'][:4] if movie_data['release_date'] else 'N/A'}) - Rating: {movie_data['vote_average']}")
                    
                    time.sleep(0.3)  # Rate limiting
                    
                except requests.exceptions.Timeout:
                    print(f"    Timeout fetching details for movie {movie_id}")
                    continue
                except Exception as e:
                    print(f"    Error fetching movie {movie_id}: {e}")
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
        time.sleep(1)  # Rate limiting between pages
    
    return pd.DataFrame(movies)

if __name__ == "__main__":
    print("=" * 60)
    print("Fetching 100 Latest Kannada Movies from TMDB")
    print("=" * 60)
    
    kannada_df = fetch_kannada_movies_batch(target_count=100)
    
    print(f"\n{'=' * 60}")
    print(f"Successfully fetched {len(kannada_df)} Kannada movies")
    print(f"{'=' * 60}")
    
    if len(kannada_df) == 0:
        print("\n❌ No movies fetched. Please check your internet connection and try again.")
        exit(1)
    
    # Load existing dataset
    try:
        existing_df = pd.read_csv('data/tmdb_5000_movies.csv')
        print(f"\nLoaded {len(existing_df)} existing movies")
        
        # Remove old Kannada movies first
        existing_df = existing_df[existing_df['original_language'] != 'kn']
        print(f"Removed old Kannada movies, now have {len(existing_df)} movies")
        
        # Combine datasets
        combined_df = pd.concat([existing_df, kannada_df], ignore_index=True)
        
        # Remove duplicates based on movie id
        combined_df = combined_df.drop_duplicates(subset=['id'], keep='last')
        
        print(f"Total movies after merge: {len(combined_df)}")
        print(f"Kannada movies in dataset: {len(combined_df[combined_df['original_language'] == 'kn'])}")
        
        # Save to CSV
        combined_df.to_csv('data/tmdb_5000_movies.csv', index=False)
        print("\n✓ Saved to data/tmdb_5000_movies.csv")
        
        # Show top 10 by rating
        print("\n" + "=" * 60)
        print("Top 10 Kannada Movies by Rating:")
        print("=" * 60)
        top_10 = kannada_df.nlargest(10, 'vote_average')[['title', 'release_date', 'vote_average', 'vote_count']]
        for idx, row in top_10.iterrows():
            year = row['release_date'][:4] if row['release_date'] else 'N/A'
            print(f"  {row['title']} ({year}) - ⭐ {row['vote_average']:.1f} ({row['vote_count']} votes)")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        # Save as separate file
        kannada_df.to_csv('data/kannada_movies_new.csv', index=False)
        print("✓ Saved to data/kannada_movies_new.csv (separate file)")
