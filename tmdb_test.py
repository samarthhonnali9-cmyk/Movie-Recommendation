import requests

api_key = "4625ddeab6ebadaacad40afb739d716b"  # Use your TMDB API key here
url = f"https://api.themoviedb.org/3/movie/19995?api_key={api_key}"

try:
    response = requests.get(url, timeout=10)
    print("Status Code:", response.status_code)
    print("Response:", response.text[:500])
except Exception as e:
    print("Error:", e)
