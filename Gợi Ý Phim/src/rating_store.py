from collections import defaultdict

import numpy as np


class RatingStore:
    def __init__(self, movies, ratings):
        self.movies = movies
        self._by_user = defaultdict(list)    # diem cua user
        self._by_movie = defaultdict(list)   # diem cua phim
        self.orphan_ratings = []             # rating co movie_id khong ton tai trong u.item

        for r in ratings:
            if r.movie_id not in movies:
                # Ko tim thay movie_id trong movies, them vao orphan_ratings
                self.orphan_ratings.append(r)
                continue
            self._by_user[r.user_id].append(r)
            self._by_movie[r.movie_id].append(r)

    # Tra cuu
    def get_movie(self, movie_id):
        return self.movies.get(movie_id)

    def has_user(self, user_id):
        return user_id in self._by_user

    def user_ids(self):
        return sorted(self._by_user)

    def get_user_ratings(self, user_id):
        #danh sach rating cua user_id, tra ve khong neu ko co
        return list(self._by_user.get(user_id, []))

    def get_movie_ratings(self, movie_id):
        #danh sach rating cua movie_id, tra ve khong neu ko co
        return list(self._by_movie.get(movie_id, []))

    def title_of(self, movie_id):
        movie = self.get_movie(movie_id)
        return movie.title_with_year() if movie else None

    #thong ke
    @property
    def rating_count(self):
        return sum(len(v) for v in self._by_user.values())

    def movie_rating_count(self, movie_id):
        return len(self._by_movie.get(movie_id, []))

    #diem TB cua phim
    def movie_mean(self, movie_id):
        ratings = self._by_movie.get(movie_id, [])
        if not ratings:
            return None
        return float(np.mean([r.value for r in ratings]))

    #diem TB cua user
    def user_mean(self, user_id):
        ratings = self._by_user.get(user_id, [])
        if not ratings:
            return None
        return float(np.mean([r.value for r in ratings]))

    #diem TB cua toan bo rating
    def global_mean(self):
        values = [r.value for r in self._iter_ratings()]
        if not values:
            return None
        return float(np.mean(values))

    def rating_distribution(self, min_rating=1, max_rating=5):
        values = np.array([r.value for r in self._iter_ratings()], dtype=int)
        if values.size:
            counts = np.bincount(values, minlength=max_rating + 1)
        else:
            counts = np.zeros(max_rating + 1, dtype=int)
        return {score: int(counts[score]) for score in range(min_rating, max_rating + 1)}

#tinh mot lan cho moi phim: {movie_id: (so rating, diem trung binh)}, chi gom phim co it nhat 1 rating"""
    def movie_stats(self):
        """Tinh mot lan cho moi phim: {movie_id: (so rating, diem trung binh)}.
        Chi gom phim co it nhat 1 rating."""
        ratings = list(self._iter_ratings())
        if not ratings:
            return {}

        ids = np.array([r.movie_id for r in ratings], dtype=int)
        values = np.array([r.value for r in ratings], dtype=float)

        counts = np.bincount(ids)                    #dem theo movie_id
        sums = np.bincount(ids, weights=values)      #tong diem theo movie_id

        stats = {}
        for movie_id in np.nonzero(counts)[0]:
            n = int(counts[movie_id])
            stats[int(movie_id)] = (n, float(sums[movie_id] / n))
        return stats

    def _iter_ratings(self):
        for ratings in self._by_user.values():
            yield from ratings


if __name__ == "__main__":
    from src.loaders import load_genres, load_movies, load_ratings

    genre_names = load_genres("data/ml-100k/u.genre")
    movies, _ = load_movies("data/ml-100k/u.item", genre_names)
    ratings, _ = load_ratings("data/ml-100k/u.data")
    store = RatingStore(movies, ratings)

    print("Total rating in the category:", store.rating_count)
    print("What is this movie? :", len(store.orphan_ratings))
    print("User IDs:", len(store.user_ids()))
    print("Global average rating:", round(store.global_mean(), 4))
    print("Rating distribution:", store.rating_distribution())
    print("Movie 1:", store.title_of(1), "| number of ratings:", store.movie_rating_count(1),
          "| average:", round(store.movie_mean(1), 3))
    print("unknown user 99999:", store.get_user_ratings(99999), store.user_mean(99999))