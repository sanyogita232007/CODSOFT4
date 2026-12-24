import streamlit as st
from data import movies, ratings
from recommender import Hybrid, ContentBased, Collaborative

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")
st.title("🎬 Movie Recommendation System")
st.caption("Hybrid: Content-Based + Collaborative Filtering")

# Session state for live rating updates
if 'user_ratings' not in st.session_state:
    st.session_state.user_ratings = {u: dict(r) for u, r in ratings.items()}

hybrid = Hybrid(movies, st.session_state.user_ratings, alpha=0.6)
cb = ContentBased(movies)
cf = Collaborative(st.session_state.user_ratings)

st.sidebar.header("⚙️ Controls")
user = st.sidebar.selectbox("Select User", list(st.session_state.user_ratings.keys()) + ["NewUser"])
top_n = st.sidebar.slider("How many recommendations?", 3, 10, 5)
method = st.sidebar.radio("Method", ["Hybrid 🏆", "Content-Based", "Collaborative"])

# Genre filter
genre_filter = st.sidebar.selectbox(
    "Filter by Genre",
    ["All", "action", "sci-fi", "drama", "crime", "animation", "comedy", "romance"]
)

# Rate a movie
st.sidebar.markdown("---")
st.sidebar.subheader("⭐ Rate a Movie")
if user != "NewUser":
    unrated_ids = [m for m in movies['movie_id'] if m not in st.session_state.user_ratings.get(user, {})]
    if unrated_ids:
        unrated_titles = movies[movies['movie_id'].isin(unrated_ids)]['title'].tolist()
        selected_title = st.sidebar.selectbox("Movie", unrated_titles)
        selected_id = int(movies[movies['title'] == selected_title]['movie_id'].values[0])
        new_rating = st.sidebar.slider("Your Rating", 1, 5, 4)
        if st.sidebar.button("Submit Rating"):
            st.session_state.user_ratings.setdefault(user, {})[selected_id] = new_rating
            st.sidebar.success(f"Rated {selected_title} ⭐{new_rating}!")
            st.rerun()

already_rated = set(st.session_state.user_ratings.get(user, {}).keys())

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader(f"👤 {user}'s Ratings")
    if user in st.session_state.user_ratings and st.session_state.user_ratings[user]:
        for mid, r in st.session_state.user_ratings[user].items():
            title = movies[movies['movie_id'] == mid]['title'].values[0]
            st.write(f"⭐ {r}/5 — **{title}**")
    else:
        st.info("New user — using popularity fallback.")

with col2:
    st.subheader("🎯 Recommendations")
    if method == "Hybrid 🏆":
        recs = hybrid.recommend(user, top_n + len(already_rated) + 5)
    elif method == "Content-Based":
        liked = [m for m, r in st.session_state.user_ratings.get(user, {}).items() if r >= 4]
        recs = [[m, t, g, 0.0] for m, t, g in cb.recommend(liked, top_n + len(already_rated) + 5)]
    else:
        recs = [[m, movies[movies['movie_id']==m]['title'].values[0],
                 movies[movies['movie_id']==m]['genres'].values[0], 0.0]
                for m in cf.recommend(user, top_n + len(already_rated) + 5)]

    recs = [r for r in recs if r[0] not in already_rated]
    if genre_filter != "All":
        recs = [r for r in recs if genre_filter in r[2].lower()]
    recs = recs[:top_n]

    if not recs:
        st.warning("No recommendations for this filter. Try another genre/user.")
    else:
        for mid, title, genres, score in recs:
            c1, c2 = st.columns([1, 4])
            with c1:
                st.markdown("# 🎬")
            with c2:
                st.markdown(f"### {title}")
                st.caption(f"Genres: `{genres}`")
                if score > 0:
                    st.progress(min(score, 1.0), text=f"Score: {score:.2f}")
            st.divider()

st.sidebar.markdown("---")
st.sidebar.markdown("**Built with:**\n- TF-IDF + Cosine Similarity\n- User-User Collaborative Filtering\n- Rank Fusion Hybrid\n- Live Rating + Genre Filter")