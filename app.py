import pickle
import streamlit as st
import requests
import pandas as pd
import sqlite3
import hashlib

# -----------------------------
# DATABASE (Login System)
# -----------------------------
conn = sqlite3.connect('users.db', check_same_thread=False)
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT)''')

conn.commit()

# -----------------------------
# AUTH FUNCTIONS
# -----------------------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    try:
        c.execute("INSERT INTO users VALUES (?, ?)", (username, hash_password(password)))
        conn.commit()
        return True
    except:
        return False

def login_user(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (username, hash_password(password)))
    return c.fetchone()

# -----------------------------
# SESSION STATE
# -----------------------------
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

# -----------------------------
# LOGIN / REGISTER UI
# -----------------------------
if not st.session_state.logged_in:

    menu = st.sidebar.selectbox("Menu", ["Login", "Register"])

    if menu == "Login":
        st.subheader("Login")
        user = st.text_input("Username")
        pwd = st.text_input("Password", type='password')

        if st.button("Login"):
            if login_user(user, pwd):
                st.session_state.logged_in = True
                st.success("Login successful")
            else:
                st.error("Invalid username or password")

    elif menu == "Register":
        st.subheader("Register")
        new_user = st.text_input("Username")
        new_pwd = st.text_input("Password", type='password')

        if st.button("Register"):
            if register_user(new_user, new_pwd):
                st.success("Account created")
            else:
                st.error("User already exists")

# -----------------------------
# MAIN APP (YOUR CODE UNCHANGED)
# -----------------------------
if st.session_state.logged_in:

    if st.button("Logout"):
        st.session_state.logged_in = False

    # Load data
    with open('movie_data.pkl','rb') as file:
        movies, cosine_sim=pickle.load(file)

    # Recommendation function
    def get_recommendations(title):
        idx = movies[movies['title'] == title].index[0]
        sim_scores = list(enumerate(cosine_sim[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:11]
        movie_indices = [i[0] for i in sim_scores]
        return movies.iloc[movie_indices]

    # Poster function
    def fetch_poster(movie_id):
        try:
            api_key = '7b995d3c6fd91a2284b4ad8cb390c7b8'
            url = f'https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}'
            response = requests.get(url, timeout=5)

            if response.status_code != 200:
                return "https://placehold.co/300x450?text=No+Image"

            data = response.json()
            poster_path = data.get('poster_path')

            if poster_path:
                return f'https://image.tmdb.org/t/p/w500{poster_path}'
        except:
            pass

        return "https://placehold.co/300x450?text=No+Image"

    # UI
    st.title("MOVIE RECOMMENDATION SYSTEM")

    selected_movie = st.selectbox("Select a movie:", movies['title'].values)

    if st.button('Recommend'):
        recommendations = get_recommendations(selected_movie)

        cols = st.columns(5)

        for i, col in enumerate(cols):
            if i < len(recommendations):
                with col:
                    movie_title = recommendations.iloc[i].title
                    movie_id = recommendations.iloc[i].movie_id
                    
                    poster_url = fetch_poster(movie_id)

                    st.image(poster_url)
                    st.write(movie_title)