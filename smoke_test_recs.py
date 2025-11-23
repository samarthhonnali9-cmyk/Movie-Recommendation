import pickle
import pandas as pd
import numpy as np

# load pickles
movies = pd.read_pickle('movielist.pkl')
sim1 = pd.read_pickle('cosine_sim1.pkl')
sim2 = pd.read_pickle('cosine_sim2.pkl')
sim3 = pd.read_pickle('cosine_sim3.pkl')
similarity = np.concatenate((sim1, sim2, sim3), axis=0)

# load movies csv and build id->lang map
movies_csv = pd.read_csv('data/tmdb_5000_movies.csv')
if 'id' in movies_csv.columns:
    id_col = 'id'
elif 'movie_id' in movies_csv.columns:
    id_col = 'movie_id'
else:
    id_col = None

lang_map = {}
if id_col:
    try:
        for _, row in movies_csv.iterrows():
            try:
                raw_id = row[id_col]
                if pd.isna(raw_id):
                    continue
                mid = int(float(raw_id))
            except Exception:
                continue
            lang_map[mid] = str(row.get('original_language', ''))
    except Exception as e:
        print('Failed building lang_map:', e)

# build hindi titles
hindi_titles = set(movies_csv[movies_csv.get('original_language') == 'hi']['title'].astype(str).tolist())

# helper to get neighbours
def get_recommendations(title, k=8, lang_required=None):
    try:
        idx = movies[movies['title'] == title].index[0]
    except Exception:
        return []
    distances = sorted(list(enumerate(similarity[idx])), reverse=True, key=lambda x: x[1])
    recs = []
    for score in distances[1:]:
        if len(recs) >= k:
            break
        i = score[0]
        mid = movies.iloc[i]['movie_id']
        try:
            mid_i = int(mid)
        except Exception:
            mid_i = None
        if lang_required and mid_i is not None:
            if lang_map.get(mid_i) != lang_required:
                continue
        recs.append((movies.iloc[i]['title'], mid_i, lang_map.get(mid_i)))
    return recs

# sample a few Hindi titles from movielist that are also in hindi_titles
candidates = [t for t in movies['title'].tolist() if t in hindi_titles]
print('Found', len(candidates), 'Hindi titles present in movielist.pkl')
for title in candidates[:5]:
    recs = get_recommendations(title, k=8, lang_required='hi')
    print('\nTitle:', title)
    if not recs:
        print('  No recommendations found or none match Hindi filter')
    else:
        for r in recs:
            print('  ->', r)

print('\nSmoke test complete')
