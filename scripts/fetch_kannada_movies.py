import requests
import pandas as pd
import time
import ast

TMDB_API_KEY = "4625ddeab6ebadaacad40afb739d716b"

def fetch_kannada_movies(num_pages=5):
    """Fetch Kannada movies from TMDB API"""
    movies = []
    
    for page in range(1, num_pages + 1):
        print(f"Fetching page {page}...")
        url = f"https://api.themoviedb.org/3/discover/movie?api_key={TMDB_API_KEY}&with_original_language=kn&page={page}&sort_by=popularity.desc"
        
        try:
            response = requests.get(url)
            data = response.json()
            
            for movie in data.get('results', []):
                movie_id = movie['id']
                
                # Get detailed info for each movie
                detail_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}"
                detail_response = requests.get(detail_url)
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
                    'keywords': '[]',  # Would need separate API call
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
                print(f"  Added: {movie_data['title']}")
                
                time.sleep(0.25)  # Rate limiting
                
        except Exception as e:
            print(f"Error on page {page}: {e}")
            continue
    
    return pd.DataFrame(movies)

if __name__ == "__main__":
    print("Fetching Kannada movies from TMDB...")
    kannada_df = fetch_kannada_movies(num_pages=5)
    
    print(f"\nFetched {len(kannada_df)} Kannada movies")
    
    # Load existing dataset
    try:
        existing_df = pd.read_csv('data/tmdb_5000_movies.csv')
        print(f"Loaded {len(existing_df)} existing movies")
        
        # Combine datasets
        combined_df = pd.concat([existing_df, kannada_df], ignore_index=True)
        
        # Remove duplicates based on movie id
        combined_df = combined_df.drop_duplicates(subset=['id'], keep='first')
        
        print(f"Total movies after merge: {len(combined_df)}")
        
        # Save to CSV
        combined_df.to_csv('data/tmdb_5000_movies.csv', index=False)
        print("✓ Saved to data/tmdb_5000_movies.csv")
        
        # Also update the pickle file if it exists
        try:
            import pickle
            # Recreate movielist.pkl with new data
            print("\nNote: You may need to regenerate movielist.pkl with the new data")
        except:
            pass
            
    except Exception as e:
        print(f"Error: {e}")
        # Save as separate file
        kannada_df.to_csv('data/kannada_movies.csv', index=False)
        print("✓ Saved to data/kannada_movies.csv (separate file)")
