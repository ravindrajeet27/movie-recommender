import streamlit as st
import pickle
import requests
import os

# 🔐 API Key
API_KEY = "37b95770df50dce61201d58c967afd2e"

# -----------------------------
# Ensure model folder exists
# -----------------------------
if not os.path.exists("model"):
    os.makedirs("model")

similarity_path = "model/similarity.pkl"

# -----------------------------
# Safe download function
# -----------------------------
def download_file(url, save_path):
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))

    with open(save_path, "wb") as file:
        for chunk in response.iter_content(chunk_size=1024):
            if chunk:
                file.write(chunk)

# -----------------------------
# Download similarity file safely
# -----------------------------
import gdown

similarity_path = "model/similarity.pkl"
url = "https://drive.google.com/uc?id=1mHnCGC6SnPiTRfO3pmhkTqzt_k-1U3dr"

# -----------------------------
# Download similarity file safely
# -----------------------------
if not os.path.exists(similarity_path):
    with st.spinner("Downloading model... please wait ⏳"):
        gdown.download(url, similarity_path, quiet=False)

# -----------------------------
# Load data
# -----------------------------
movies = pickle.load(open('model/movie_list.pkl', 'rb'))

try:
    similarity = pickle.load(open(similarity_path, "rb"))
except:
    st.error("Model file corrupted. Re-downloading...")
    os.remove(similarity_path)
    gdown.download(url, similarity_path, quiet=False)
    similarity = pickle.load(open(similarity_path, "rb"))

# -----------------------------
# Fetch poster
# -----------------------------
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
        response = requests.get(url, timeout=5)
        data = response.json()

        poster_path = data.get('poster_path')

        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path
        else:
            return "https://via.placeholder.com/500x750?text=No+Image"

    except:
        return "https://via.placeholder.com/500x750?text=Error"

# -----------------------------
# Recommendation function
# -----------------------------
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])),
                       reverse=True,
                       key=lambda x: x[1])[1:6]

    recommended_movie_names = []
    recommended_movie_posters = []

    for i in distances:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_posters.append(fetch_poster(movie_id))
        recommended_movie_names.append(movies.iloc[i[0]].title)

    return recommended_movie_names, recommended_movie_posters

# -----------------------------
# UI
# -----------------------------
st.header('🎬 Movie Recommender System')

movie_list = movies['title'].values

selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movie_list
)

if st.button('Show Recommendation'):
    names, posters = recommend(selected_movie)

    cols = st.columns(5)

    for i in range(5):
        with cols[i]:
            st.image(posters[i])
            st.caption(names[i])