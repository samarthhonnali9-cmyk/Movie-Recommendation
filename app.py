import streamlit as st
import pandas as pd
import requests
import ast
import time

# ===========================
# PAGE CONFIG + OTT CSS
# ===========================
st.set_page_config(page_title="Movie Recommender", layout="wide")

st.markdown("""
    <style>
        body { background-color: #0d0d0d; }
        .main { background-color: #0d0d0d; }

        .movie-card {
            padding: 5px;
            border-radius: 10px;
            background: #111;
            transition: 0.3s;
            margin-bottom: 20px;
        }
        .movie-card:hover {
            transform: scale(1.05);
            background: #222;
        }
        .movie-title {
            font-size: 15px;
            font-weight: 600;
            color: white;
            text-align: center;
            margin-top: 5px;
        }
        .movie-genre {
            font-size: 11px;
            color: #cccccc;
            text-align: center;
        }
        h2, h3, h4, label, p, .stTextInput>label {
            color: white !important;
        }
        .popup-box {
            background: #111;
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #333;
        }
    </style>
""", unsafe_allow_html=True)

# ===========================
# API KEYS
# ===========================
TMDB_KEY = "4625ddeab6ebadaacad40afb739d716b"
OMDB_KEY = "2aff02ad"
TMDB_IMAGE = "https://image.tmdb.org/t/p/w500"

# ===========================
# LOAD MOVIE DATASET
# ===========================
@st.cache_resource
def load_movies():
    try:
        df = pd.read_pickle("movielist.pkl")
        # If pickle doesn't have required columns, load from CSV
        if "genres_text" not in df.columns or "lang_code" not in df.columns:
            df_csv = pd.read_csv("data/tmdb_5000_movies.csv")
            # Merge the data
            if "id" in df_csv.columns:
                df_csv = df_csv.rename(columns={"id": "movie_id"})
            df = df.merge(df_csv[["movie_id", "genres", "original_language"]], on="movie_id", how="left")
    except:
        df = pd.read_csv("data/tmdb_5000_movies.csv")

    # fix title
    if "title" not in df and "original_title" in df:
        df = df.rename(columns={"original_title": "title"})

    # process genres
    def extract_gen(gen):
        try:
            if pd.isna(gen):
                return "Unknown"
            arr = ast.literal_eval(gen)
            return ", ".join([g["name"] for g in arr])
        except:
            return "Unknown"

    if "genres" in df.columns:
        df["genres_text"] = df["genres"].apply(extract_gen)
    elif "genres_text" not in df.columns:
        df["genres_text"] = "Unknown"

    # Handle language
    if "lang_code" not in df.columns:
        if "original_language" in df.columns:
            df["lang_code"] = df["original_language"].fillna("en")
        else:
            df["lang_code"] = "en"
    
    df["lang_code"] = df["lang_code"].fillna("en")

    if "movie_id" not in df.columns:
        df["movie_id"] = df.get("id", df.index)
    
    # Load cast data
    try:
        credits_df = pd.read_csv("data/tmdb_5000_credits.csv")
        df = df.merge(credits_df[["movie_id", "cast"]], on="movie_id", how="left")
    except:
        df["cast"] = "[]"
    
    # Filter to only keep 3 languages: English, Hindi, Kannada
    allowed_languages = ['en', 'hi', 'kn']
    df = df[df["lang_code"].isin(allowed_languages)]
    
    print(f"Loaded {len(df)} movies in {len(df['lang_code'].unique())} languages")

    return df

movies = load_movies()

# ===========================
# FETCH POSTER
# ===========================
@st.cache_data
def get_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_KEY}"
        data = requests.get(url).json()
        poster = data.get("poster_path")
        return TMDB_IMAGE + poster if poster else "https://via.placeholder.com/300x450"
    except:
        return "https://via.placeholder.com/300x450"


# ===========================
# FETCH IMDB RATING
# ===========================
@st.cache_data
def get_imdb_rating(movie_id):
    try:
        # Step 1 → TMDB external_ids
        ex_url = f"https://api.themoviedb.org/3/movie/{movie_id}/external_ids?api_key={TMDB_KEY}"
        external = requests.get(ex_url).json()
        imdb_id = external.get("imdb_id")

        if not imdb_id:
            return "N/A"

        # Step 2 → OMDB lookup for rating
        omdb_url = f"http://www.omdbapi.com/?i={imdb_id}&apikey={OMDB_KEY}"
        omdb_data = requests.get(omdb_url).json()

        return omdb_data.get("imdbRating", "N/A")

    except:
        return "N/A"


# ===========================
# FETCH TRENDING MOVIES (Recent, Popular, High-Rated)
# ===========================
@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_trending_movies():
    try:
        # Get trending movies from TMDB (recent + popular)
        url = f"https://api.themoviedb.org/3/trending/movie/week?api_key={TMDB_KEY}"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        # Filter for recent movies with good ratings
        trending = []
        for movie in data.get('results', []):
            # Only include movies with vote_average >= 6.5 and recent release
            if movie.get('vote_average', 0) >= 6.5:
                trending.append(movie['id'])
        
        return trending[:20]
    except:
        return []


# ===========================
# FETCH MOVIE TRAILER
# ===========================
@st.cache_data
def get_trailer(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos?api_key={TMDB_KEY}"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        # Look for YouTube trailer
        for video in data.get('results', []):
            if video.get('type') == 'Trailer' and video.get('site') == 'YouTube':
                return f"https://www.youtube.com/watch?v={video.get('key')}"
        
        return None
    except:
        return None


# ===========================
# FETCH STREAMING PROVIDERS
# ===========================
@st.cache_data
def get_streaming_providers(movie_id):
    try:
        # Get watch providers for India (IN)
        url = f"https://api.themoviedb.org/3/movie/{movie_id}/watch/providers?api_key={TMDB_KEY}"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        providers = {}
        
        # Check for India (IN) providers
        if "results" in data and "IN" in data["results"]:
            india_data = data["results"]["IN"]
            
            # Streaming providers (flatrate)
            if "flatrate" in india_data:
                providers["streaming"] = [p["provider_name"] for p in india_data["flatrate"]]
            
            # Rent providers
            if "rent" in india_data:
                providers["rent"] = [p["provider_name"] for p in india_data["rent"]]
            
            # Buy providers
            if "buy" in india_data:
                providers["buy"] = [p["provider_name"] for p in india_data["buy"]]
        
        return providers
    except:
        return {}


# ===========================
# SESSION STATE
# ===========================
if "prefs" not in st.session_state:
    st.session_state.prefs = {"languages": [], "genres": []}

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

if "details_movie" not in st.session_state:
    st.session_state.details_movie = None

if "explore_list" not in st.session_state:
    st.session_state.explore_list = None

if "explore_movie_title" not in st.session_state:
    st.session_state.explore_movie_title = None

if "page" not in st.session_state:
    st.session_state.page = "Home"


# ===========================
# WATCHLIST FUNCTIONS
# ===========================
def add_to_watchlist(movie):
    if movie["movie_id"] not in [m["movie_id"] for m in st.session_state.watchlist]:
        st.session_state.watchlist.append(movie)

def remove_from_watchlist(movie_id):
    st.session_state.watchlist = [
        m for m in st.session_state.watchlist
        if m["movie_id"] != movie_id
    ]
# ===========================
# FILTER MOVIES
# ===========================
def filter_movies(df, languages, genres, query):
    res = df.copy()

    # Filter by selected languages (only if languages are specified)
    if languages:
        langs = [l.lower() for l in languages]
        res = res[res["lang_code"].str.lower().isin(langs)]

    # Filter by genres - STRICT: movie must have ALL selected genres
    if genres:
        for g in genres:
            # Remove emoji from genre name for matching
            genre_name = g.split()[-1] if " " in g else g  # Get last word (genre name without emoji)
            res = res[res["genres_text"].str.lower().str.contains(genre_name.lower(), na=False)]

    # Search query
    if query.strip():
        q = query.lower()
        res = res[
            res["title"].str.lower().str.contains(q, na=False) |
            res["genres_text"].str.lower().str.contains(q, na=False)
        ]

    return res


# ===========================
# "MORE LIKE THIS" (Enhanced: cast, genres, storyline)
# ===========================
def similar_movies(movie_id, df, top_n=12):
    base = df[df["movie_id"] == movie_id]
    if base.empty:
        return pd.DataFrame()

    base = base.iloc[0]
    base_lang = base["lang_code"].lower()
    base_genres = [g.strip().lower() for g in str(base["genres_text"]).split(",") if g.strip()]
    base_overview = str(base.get("overview", "")).lower()
    
    # Extract cast (top 3 actors)
    base_cast = []
    try:
        cast_data = ast.literal_eval(str(base.get("cast", "[]")))
        base_cast = [actor.get("name", "").lower() for actor in cast_data[:3]]
    except:
        base_cast = []
    
    # Extract keywords from overview
    base_keywords = set(base_overview.split()) if base_overview else set()
    
    # Calculate similarity score for each movie
    def calculate_similarity(row):
        if row["movie_id"] == movie_id:
            return 0
        
        score = 0
        
        # Same language (high priority)
        if row["lang_code"].lower() == base_lang:
            score += 10
        
        # Genre matching
        movie_genres = [g.strip().lower() for g in str(row["genres_text"]).split(",") if g.strip()]
        genre_matches = len(set(base_genres) & set(movie_genres))
        score += genre_matches * 5
        
        # Cast matching (hero/actors)
        try:
            movie_cast_data = ast.literal_eval(str(row.get("cast", "[]")))
            movie_cast = [actor.get("name", "").lower() for actor in movie_cast_data[:5]]
            cast_matches = len(set(base_cast) & set(movie_cast))
            score += cast_matches * 8  # High weight for same actors
        except:
            pass
        
        # Storyline similarity (overview keywords)
        movie_overview = str(row.get("overview", "")).lower()
        if movie_overview and base_overview:
            movie_keywords = set(movie_overview.split())
            # Common meaningful words
            common_words = base_keywords & movie_keywords
            # Filter out common stop words
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'is', 'are', 'was', 'were'}
            meaningful_common = common_words - stop_words
            score += len(meaningful_common) * 0.5
        
        return score
    
    # Calculate scores
    df_copy = df[df["movie_id"] != movie_id].copy()
    df_copy["similarity_score"] = df_copy.apply(calculate_similarity, axis=1)
    
    # Sort by similarity score
    sim = df_copy.sort_values("similarity_score", ascending=False)
    
    # Filter to at least have same language or genre match
    sim = sim[sim["similarity_score"] > 0]
    
    # If not enough results, add same language movies
    if len(sim) < top_n:
        same_lang = df[(df["movie_id"] != movie_id) & (df["lang_code"].str.lower() == base_lang)]
        sim = pd.concat([sim, same_lang]).drop_duplicates(subset=["movie_id"]).head(top_n)
    
    return sim.head(top_n)


# ===========================
# DETAILS POPUP
# ===========================
def show_movie_details(movie):
    poster = get_poster(movie["movie_id"])
    rating = get_imdb_rating(movie["movie_id"])
    trailer_url = get_trailer(movie["movie_id"])

    col1, col2 = st.columns([1, 2])

    with col1:
        st.image(poster, use_container_width=True)

    with col2:
        st.markdown(f"## {movie['title']}")
        st.markdown(f"**Language:** {movie['lang_code'].upper()}")
        st.markdown(f"**Genres:** {movie['genres_text']}")
        st.markdown(f"**IMDB Rating ⭐:** {rating}")
        
        # Show cast
        try:
            cast_data = ast.literal_eval(str(movie.get("cast", "[]")))
            if cast_data:
                cast_names = [actor.get("name", "") for actor in cast_data[:5]]
                if cast_names:
                    st.markdown(f"**Cast:** {', '.join(cast_names)}")
        except:
            pass
        
        # Show overview if available
        if "overview" in movie and movie["overview"]:
            st.markdown("---")
            st.markdown("**Overview:**")
            st.write(movie["overview"])
        
        # Get streaming providers
        providers = get_streaming_providers(movie["movie_id"])
        
        if providers:
            st.markdown("---")
            st.markdown("### 📺 Where to Watch")
            
            if "streaming" in providers and providers["streaming"]:
                st.markdown("**🎬 Stream:**")
                for provider in providers["streaming"]:
                    st.markdown(f"- {provider}")
            
            if "rent" in providers and providers["rent"]:
                st.markdown("**💰 Rent:**")
                for provider in providers["rent"]:
                    st.markdown(f"- {provider}")
            
            if "buy" in providers and providers["buy"]:
                st.markdown("**🛒 Buy:**")
                for provider in providers["buy"]:
                    st.markdown(f"- {provider}")
        else:
            st.markdown("---")
            st.info("Streaming information not available for this movie")

        st.write("---")
        
        # Add/Remove Watchlist Button
        if movie["movie_id"] in [m["movie_id"] for m in st.session_state.watchlist]:
            if st.button("❌ Remove from Watchlist"):
                remove_from_watchlist(movie["movie_id"])
                st.rerun()
        else:
            if st.button("❤️ Add to Watchlist"):
                add_to_watchlist(movie)
                st.rerun()

        if st.button("⬅️ Back"):
            st.session_state.details_movie = None
            st.rerun()


# ===========================
# MOVIE CARD UI (Rows, No Slider)
# ===========================
def render_movies(df, title="Recommended"):
    if title:
        st.markdown(f"## 🎞 {title}")

    df = df.reset_index(drop=True)
    cols_per_row = 6
    rows = (len(df) + cols_per_row - 1) // cols_per_row

    for r in range(rows):
        cols = st.columns(cols_per_row)
        for i, col in enumerate(cols):
            idx = r * cols_per_row + i
            if idx >= len(df):
                break

            movie = df.iloc[idx]
            poster = get_poster(movie["movie_id"])

            with col:
                # Get rating from dataset (faster than API call)
                rating = movie.get('vote_average', 0)
                rating_display = f"⭐ {rating:.1f}" if rating > 0 else "⭐ N/A"
                
                st.markdown(
                    f"""
                    <div class="movie-card">
                        <img src="{poster}" style="width:100%; border-radius:10px;">
                        <div class="movie-title">{movie['title']}</div>
                        <div class="movie-genre">{movie['genres_text']}</div>
                        <div class="movie-genre">{rating_display}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if st.button("More Details", key=f"details_{movie['movie_id']}"):
                    st.session_state.details_movie = movie
                    st.rerun()

                if st.button("More Like This", key=f"more_{movie['movie_id']}"):
                    st.session_state.explore_list = similar_movies(movie["movie_id"], movies)
                    st.session_state.explore_movie_title = movie['title']
                    st.rerun()
    
    # Show "More Like This" results immediately after the grid if available
    if st.session_state.explore_list is not None and not st.session_state.explore_list.empty:
        st.markdown("---")
        st.markdown(f"### 🎬 More Like: {st.session_state.get('explore_movie_title', 'Selected Movie')}")
        
        explore_df = st.session_state.explore_list.reset_index(drop=True)
        explore_cols_per_row = 6
        explore_rows = (len(explore_df) + explore_cols_per_row - 1) // explore_cols_per_row
        
        for r in range(explore_rows):
            cols = st.columns(explore_cols_per_row)
            for i, col in enumerate(cols):
                idx = r * explore_cols_per_row + i
                if idx >= len(explore_df):
                    break
                
                movie = explore_df.iloc[idx]
                poster = get_poster(movie["movie_id"])
                
                with col:
                    rating = movie.get('vote_average', 0)
                    rating_display = f"⭐ {rating:.1f}" if rating > 0 else "⭐ N/A"
                    
                    st.markdown(
                        f"""
                        <div class="movie-card">
                            <img src="{poster}" style="width:100%; border-radius:10px;">
                            <div class="movie-title">{movie['title']}</div>
                            <div class="movie-genre">{movie['genres_text']}</div>
                            <div class="movie-genre">{rating_display}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    if st.button("More Details", key=f"explore_details_{movie['movie_id']}"):
                        st.session_state.details_movie = movie
                        st.rerun()
        
        if st.button("✖️ Clear Recommendations"):
            st.session_state.explore_list = None
            st.session_state.explore_movie_title = None
            st.rerun()


# ===========================
# RECOMMENDATION BUILDER
# ===========================
def build_recommendations(df, prefs, query, limit=18):
    langs = prefs["languages"]
    genres = prefs["genres"]

    filtered = filter_movies(df, langs, genres, query)

    # If enough results from filter
    if len(filtered) >= limit:
        return filtered.sample(n=min(limit, len(filtered)), random_state=42)


    # Need more? Add from same language pool or all movies
    if langs:
        extra = df[df["lang_code"].str.lower().isin([l.lower() for l in langs])]
    else:
        extra = df

    combined = pd.concat([filtered, extra]).drop_duplicates(subset=['movie_id']).head(limit)
    return combined



# Initialize preferences if not set (but don't force modal)
if not st.session_state.prefs["languages"]:
    st.session_state.prefs["languages"] = ["en"]  # Default to English
    st.session_state.prefs["genres"] = []


# ===========================
# NAVIGATION WITH SETTINGS
# ===========================
col1, col2, col3, col4 = st.columns([1, 1, 4, 1])
with col1:
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.page = "Home"
        st.session_state.explore_list = None  # Clear recommendations when switching pages
        st.rerun()
with col2:
    if st.button("🔍 Search", use_container_width=True):
        st.session_state.page = "Search"
        st.rerun()
with col4:
    if st.button("⚙️ Settings", use_container_width=True):
        st.session_state.page = "Settings"
        st.rerun()

st.markdown("---")


# Initialize query variable
query = ""

# ===========================
# HOME PAGE - TRENDING MOVIES
# ===========================
if st.session_state.page == "Home":
    st.markdown("## 🔥 Trending Now - 2025 Releases")
    
    # Get 2025 movies with good ratings (6.5+), sorted by popularity
    # Include all 3 languages: English, Hindi, Kannada
    trending_2025 = movies[
        (pd.to_datetime(movies["release_date"], errors='coerce').dt.year == 2025) &
        (movies["vote_average"] >= 6.5)
    ].sort_values(["popularity", "vote_average"], ascending=[False, False]).head(12)
    
    if not trending_2025.empty:
        render_movies(trending_2025, title="")
    else:
        # Fallback to 2024-2025 popular movies if not enough 2025 movies
        trending_recent = movies[
            (pd.to_datetime(movies["release_date"], errors='coerce').dt.year >= 2024) &
            (movies["vote_average"] >= 6.0)
        ].sort_values(["popularity", "vote_average"], ascending=[False, False]).head(12)
        
        if not trending_recent.empty:
            render_movies(trending_recent, title="")
        else:
            st.info("No trending movies available for 2025")
    
    st.markdown("---")
    
    # Show trending by language (2025 releases)
    languages = [
        ("English", "en"),
        ("Hindi", "hi"),
        ("Kannada", "kn")
    ]
    
    for lang_name, lang_code in languages:
        # Get 2025 movies sorted by popularity
        lang_movies = movies[
            (movies["lang_code"] == lang_code) & 
            (pd.to_datetime(movies["release_date"], errors='coerce').dt.year == 2025)
        ].sort_values("popularity", ascending=False).head(6)
        
        # If not enough 2025 movies, get recent movies (2023+)
        if len(lang_movies) < 6:
            lang_movies = movies[
                (movies["lang_code"] == lang_code) & 
                (pd.to_datetime(movies["release_date"], errors='coerce').dt.year >= 2023)
            ].sort_values("popularity", ascending=False).head(6)
        
        # If still not enough, get all movies sorted by popularity
        if len(lang_movies) < 6:
            lang_movies = movies[movies["lang_code"] == lang_code].sort_values("popularity", ascending=False).head(6)
        
        if not lang_movies.empty:
            st.markdown(f"## 🎬 Trending {lang_name} Movies")
            
            cols = st.columns(6)
            for i, (_, movie) in enumerate(lang_movies.iterrows()):
                if i >= 6:
                    break
                    
                with cols[i]:
                    poster = get_poster(movie["movie_id"])
                    rating = movie.get('vote_average', 0)
                    rating_display = f"⭐ {rating:.1f}" if rating > 0 else "⭐ N/A"
                    
                    st.markdown(
                        f"""
                        <div class="movie-card">
                            <img src="{poster}" style="width:100%; border-radius:10px;">
                            <div class="movie-title">{movie['title']}</div>
                            <div class="movie-genre">{movie['genres_text']}</div>
                            <div class="movie-genre">{rating_display}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    if st.button("More Details", key=f"home_details_{movie['movie_id']}"):
                        st.session_state.details_movie = movie
                        st.rerun()
                    
                    if st.button("More Like This", key=f"home_more_{movie['movie_id']}"):
                        st.session_state.explore_list = similar_movies(movie["movie_id"], movies)
                        st.session_state.explore_movie_title = movie['title']
                        st.rerun()
            
            st.markdown("---")
    
    # Show "More Like This" at the bottom of Home page
    if st.session_state.explore_list is not None and not st.session_state.explore_list.empty:
        st.markdown("---")
        st.markdown(f"## 🎬 More Like: {st.session_state.get('explore_movie_title', 'Selected Movie')}")
        
        explore_df = st.session_state.explore_list.reset_index(drop=True)
        explore_cols_per_row = 6
        explore_rows = (len(explore_df) + explore_cols_per_row - 1) // explore_cols_per_row
        
        for r in range(explore_rows):
            cols = st.columns(explore_cols_per_row)
            for i, col in enumerate(cols):
                idx = r * explore_cols_per_row + i
                if idx >= len(explore_df):
                    break
                
                movie = explore_df.iloc[idx]
                poster = get_poster(movie["movie_id"])
                
                with col:
                    rating = movie.get('vote_average', 0)
                    rating_display = f"⭐ {rating:.1f}" if rating > 0 else "⭐ N/A"
                    
                    st.markdown(
                        f"""
                        <div class="movie-card">
                            <img src="{poster}" style="width:100%; border-radius:10px;">
                            <div class="movie-title">{movie['title']}</div>
                            <div class="movie-genre">{movie['genres_text']}</div>
                            <div class="movie-genre">{rating_display}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    if st.button("More Details", key=f"home_explore_details_{movie['movie_id']}"):
                        st.session_state.details_movie = movie
                        st.rerun()
        
        if st.button("✖️ Clear Recommendations"):
            st.session_state.explore_list = None
            st.session_state.explore_movie_title = None
            st.rerun()


# ===========================
# SETTINGS PAGE
# ===========================
elif st.session_state.page == "Settings":
    st.markdown("## ⚙️ Preferences")
    
    # Get available languages from dataset
    available_langs = movies["lang_code"].unique().tolist()
    
    LANGS = [
        ("English", "en"),
        ("Hindi", "hi"),
        ("Kannada", "kn")
    ]
    
    # Filter to only show languages that exist in dataset
    LANGS = [(name, code) for name, code in LANGS if code in available_langs]
    
    GENRES = [
        "💥 Action",
        "🎭 Drama", 
        "😂 Comedy",
        "💕 Romance",
        "🔪 Thriller",
        "🕵️ Crime",
        "👻 Horror",
        "🚀 Science Fiction",
        "🗺️ Adventure"
    ]
    
    st.markdown("### 🌐 Select Languages")
    lang_names = [l[0] for l in LANGS]
    
    # Get current selections
    current_lang_names = [name for name, code in LANGS if code in st.session_state.prefs["languages"]]
    
    selected_langs_names = st.multiselect(
        "Choose your preferred languages",
        lang_names,
        default=current_lang_names
    )
    
    selected_langs = [dict(LANGS)[name] for name in selected_langs_names]
    
    st.markdown("### 🎭 Select Genres")
    selected_genres = st.multiselect(
        "Choose your favorite genres",
        GENRES,
        default=st.session_state.prefs["genres"]
    )
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save Preferences", use_container_width=True):
            st.session_state.prefs["languages"] = selected_langs if selected_langs else ["en"]
            st.session_state.prefs["genres"] = selected_genres
            st.success("Preferences saved!")
            time.sleep(1)
            st.session_state.page = "Home"
            st.rerun()
    
    with col2:
        if st.button("🔄 Reset to Defaults", use_container_width=True):
            st.session_state.prefs["languages"] = ["en"]
            st.session_state.prefs["genres"] = []
            st.success("Reset to defaults!")
            time.sleep(1)
            st.rerun()


# ===========================
# SEARCH PAGE
# ===========================
elif st.session_state.page == "Search":
    st.markdown("## 🔍 Search Movies")
    
    # Language and Genre filters on Search page
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🌐 Languages")
        available_langs = movies["lang_code"].unique().tolist()
        LANGS = [
            ("English", "en"),
            ("Hindi", "hi"),
            ("Kannada", "kn")
        ]
        LANGS = [(name, code) for name, code in LANGS if code in available_langs]
        lang_names = [l[0] for l in LANGS]
        current_lang_names = [name for name, code in LANGS if code in st.session_state.prefs["languages"]]
        
        selected_langs_names = st.multiselect(
            "Select Languages",
            lang_names,
            default=current_lang_names,
            key="search_langs"
        )
        selected_langs = [dict(LANGS)[name] for name in selected_langs_names]
        st.session_state.prefs["languages"] = selected_langs if selected_langs else ["en"]
    
    with col2:
        st.markdown("### 🎭 Genres")
        GENRES = [
            "💥 Action",
            "🎭 Drama", 
            "😂 Comedy",
            "💕 Romance",
            "🔪 Thriller",
            "🕵️ Crime",
            "👻 Horror",
            "🚀 Science Fiction",
            "🗺️ Adventure"
        ]
        selected_genres = st.multiselect(
            "Select Genres",
            GENRES,
            default=st.session_state.prefs["genres"],
            key="search_genres"
        )
        st.session_state.prefs["genres"] = selected_genres
    
    st.markdown("---")
    
    # Search box
    query = st.text_input("Search", placeholder="Search by title, actor, or keyword...", label_visibility="collapsed")
    
    # ===========================
    # SEARCH RESULTS or RECOMMENDATIONS
    # ===========================
    if query.strip():
        # If user is searching, show only search results
        search_results = movies[
            movies["title"].str.lower().str.contains(query.lower(), na=False) |
            movies["genres_text"].str.lower().str.contains(query.lower(), na=False)
        ]
        
        st.markdown("---")
        if not search_results.empty:
            render_movies(search_results, f"Search Results for '{query}'")
        else:
            st.info(f"No movies found for '{query}'")
    else:
        # Show recommendations based on preferences
        recommended = build_recommendations(movies, st.session_state.prefs, query, limit=18)
        st.markdown("---")
        render_movies(recommended, "Recommended for You")


# ===========================
# RENDER DETAILS POPUP (Available on all pages) - Using Dialog
# ===========================
@st.dialog("🎬 Movie Details")
def show_details_dialog():
    movie = st.session_state.details_movie
    show_movie_details(movie)

if st.session_state.details_movie is not None:
    show_details_dialog()


# ===========================
# WATCHLIST SECTION
# ===========================
if st.session_state.watchlist:
    st.markdown("---")
    st.markdown("## ❤️ Your Watchlist")

    wl_df = pd.DataFrame(st.session_state.watchlist)
    render_movies(wl_df, "")
