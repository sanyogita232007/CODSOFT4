import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from collections import defaultdict


class ContentBased:
    def __init__(self, movies_df):
        self.movies = movies_df.reset_index(drop=True)
        tfidf = TfidfVectorizer()
        self.tfidf_matrix = tfidf.fit_transform(self.movies['genres'])
        self.similarity = cosine_similarity(self.tfidf_matrix)

    def recommend(self, liked_ids, top_n=5):
        idx = self.movies[self.movies['movie_id'].isin(liked_ids)].index
        if len(idx) == 0:
            return []
        scores = self.similarity[idx].mean(axis=0)
        scores[idx] = -1
        top = scores.argsort()[::-1][:top_n]
        return self.movies.iloc[top][['movie_id', 'title', 'genres']].values.tolist()


class Collaborative:
    def __init__(self, ratings_dict):
        self.ratings = ratings_dict
        all_movies = sorted({m for r in ratings_dict.values() for m in r})
        self.user_item = pd.DataFrame(0.0, index=list(ratings_dict.keys()),
                                      columns=all_movies)
        for user, prefs in ratings_dict.items():
            for mid, score in prefs.items():
                self.user_item.loc[user, mid] = score
        self.sim = cosine_similarity(self.user_item)

    def recommend(self, user, top_n=5):
        if user not in self.ratings:
            return []
        uid = list(self.user_item.index).index(user)
        weighted = self.sim[uid] @ self.user_item.values
        already = set(self.ratings[user].keys())
        for i, mid in enumerate(self.user_item.columns):
            if mid in already:
                weighted[i] = -1
        top = weighted.argsort()[::-1][:top_n]
        return [int(self.user_item.columns[i]) for i in top if weighted[i] > 0]


class Hybrid:
    def __init__(self, movies_df, ratings_dict, alpha=0.6):
        self.movies = movies_df
        self.ratings = ratings_dict
        self.alpha = alpha
        self.cb = ContentBased(movies_df)
        self.cf = Collaborative(ratings_dict)

    def recommend(self, user, top_n=5):
        if user not in self.ratings:
            return self._popular(top_n)

        liked = [m for m, r in self.ratings[user].items() if r >= 4]
        cb = self.cb.recommend(liked, top_n=top_n * 2)
        cf = self.cf.recommend(user, top_n=top_n * 2)

        scores = defaultdict(float)
        for rank, (mid, _, _) in enumerate(cb):
            scores[mid] += self.alpha * (1 / (rank + 1))
        for rank, mid in enumerate(cf):
            scores[mid] += (1 - self.alpha) * (1 / (rank + 1))

        top_ids = sorted(scores, key=scores.get, reverse=True)[:top_n]
        result = []
        for mid in top_ids:
            row = self.movies[self.movies['movie_id'] == mid].iloc[0]
            result.append([mid, row['title'], row['genres'], scores[mid]])
        return result

    def _popular(self, top_n):
        counts = defaultdict(int)
        for prefs in self.ratings.values():
            for m, r in prefs.items():
                if r >= 4:
                    counts[m] += 1
        top_ids = sorted(counts, key=counts.get, reverse=True)[:top_n]
        return [[m, self.movies[self.movies['movie_id']==m]['title'].values[0],
                 self.movies[self.movies['movie_id']==m]['genres'].values[0], 0.0]
                for m in top_ids]