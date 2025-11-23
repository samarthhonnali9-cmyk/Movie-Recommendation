# 🎬 Movie Recommender App

A modern movie recommendation system built with Streamlit that helps users discover movies based on their preferences, cast, genres, and storyline similarity.

## ✨ Features

- **🏠 Home Page**: Trending 2025 movies with high ratings and popularity
- **🔍 Smart Search**: Find movies by title, actor, or keyword with language and genre filters
- **🎭 Intelligent Recommendations**: "More Like This" based on cast, genres, and storyline
- **📱 Responsive Design**: Works on desktop and mobile browsers
- **⭐ Movie Details**: Cast information, ratings, overview, and streaming availability
- **❤️ Watchlist**: Save movies to watch later
- **🌐 Multi-language Support**: English, Hindi, and Kannada movies

## 🚀 Live Demo

[View Live App](https://your-app.streamlit.app) *(Deploy to get this link)*

## 📊 Dataset

- **4,000+ movies** from TMDB database
- **Languages**: English, Hindi, Kannada
- **Years**: 2000-2025 (focus on recent releases)
- **Includes**: Cast, genres, ratings, popularity, streaming info

## 🛠️ Technologies Used

- **Frontend**: Streamlit
- **Data**: TMDB API, Pandas
- **Styling**: Custom CSS
- **Deployment**: Streamlit Cloud

## 📋 Prerequisites

- Python 3.8+
- TMDB API Key (free from [themoviedb.org](https://www.themoviedb.org/settings/api))

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/movie-recommender.git
   cd movie-recommender
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Mac/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API key**
   - Create `.streamlit/secrets.toml`
   - Add your TMDB API key:
   ```toml
   tmdb_api_key = "your_api_key_here"
   ```

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

## 📁 Project Structure

```
movie-recommender/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── .streamlit/
│   └── secrets.toml               # API keys (not in git)
├── data/
│   ├── tmdb_5000_movies.csv      # Movie dataset
│   └── tmdb_5000_credits.csv     # Cast information
└── scripts/
    ├── fetch_2025_blockbusters.py # Fetch 2025 popular movies
    ├── fetch_recent_movies.py     # Fetch recent movies by language
    └── add_kannada_movies.py      # Add Kannada movies manually
```

## 🎯 Key Features Explained

### Smart Recommendations
The "More Like This" feature uses a sophisticated algorithm that considers:
- **Cast similarity** (same actors/directors)
- **Genre matching** (action, drama, comedy, etc.)
- **Storyline similarity** (based on plot keywords)
- **Language preference**

### Fast Performance
- Uses cached TMDB ratings instead of API calls
- Optimized data loading with pandas
- Streamlit caching for better performance

### Mobile Friendly
- Responsive design works on all screen sizes
- Touch-friendly buttons and navigation
- Network URL for mobile access on same WiFi

## 🔑 Environment Variables

Create `.streamlit/secrets.toml`:
```toml
tmdb_api_key = "your_tmdb_api_key"
omdb_api_key = "your_omdb_api_key"  # Optional for IMDB ratings
```

## 🚀 Deployment

### Deploy to Streamlit Cloud (Free)

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repository
4. Add secrets in the Streamlit dashboard
5. Deploy!

## 📸 Screenshots

*Add screenshots of your app here*

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [TMDB](https://www.themoviedb.org/) for the movie database API
- [Streamlit](https://streamlit.io/) for the amazing web framework
- [OMDB](http://www.omdbapi.com/) for additional movie information

## 📞 Contact

Your Name - your.email@example.com

Project Link: [https://github.com/yourusername/movie-recommender](https://github.com/yourusername/movie-recommender)

---

⭐ **Star this repository if you found it helpful!**