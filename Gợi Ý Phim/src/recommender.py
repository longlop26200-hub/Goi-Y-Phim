from collections import Counter

#Gợi ý phim bằng luật đơn giản (thể loại ưa thích của user, điểm trung bình của phim)
class RecommendationService:
    def __init__(self, store, config):
        self.store = store
        self.favorite_genres_count = config["favorite_genres_count"]
        self.min_ratings = config["recommend_min_ratings"]
        self.default_top_n = config["recommend_top_n"]
        #Tính một lần: {movie_id: (số rating, điểm trung bình)}
        self._movie_stats = store.movie_stats()

    def user_profile(self, user_id): 
        #Hồ sơ người dùng (không tồn tại hoặc chưa chấm phim nào thì trả về None)
        ratings = self.store.get_user_ratings(user_id)
        if not ratings:
            return None

        genre_counts = Counter()
        for r in ratings:
            movie = self.store.get_movie(r.movie_id)
            if movie is None:
                continue
            genre_counts.update(movie.genres)

        #Nhiều phim nhất xếp trước; bằng nhau thì theo tên thể loại cho ổn định
        favorites = sorted(genre_counts.items(), key=lambda item: (-item[1], item[0]))
        favorites = favorites[:self.favorite_genres_count]

        return {
            "user_id": user_id,
            "rating_count": len(ratings),
            "mean_rating": self.store.user_mean(user_id),
            "favorite_genres": favorites,    #list các bộ (thể loại, số phim đã có rating)
        }

    def recommend(self, user_id, top_n=None):
        profile = self.user_profile(user_id)
        if profile is None or not profile["favorite_genres"]:
            return []

        if top_n is None:
            top_n = self.default_top_n

        weights = {genre: count / profile["rating_count"]
                   for genre, count in profile["favorite_genres"]}
        seen = {r.movie_id for r in self.store.get_user_ratings(user_id)}

        rows = []
        for movie_id, (count, mean) in self._movie_stats.items():
            if movie_id in seen or count < self.min_ratings:
                continue
            movie = self.store.get_movie(movie_id)
            if movie is None:
                continue

            matched = [g for g in movie.genres if g in weights]
            if not matched:
                continue

            affinity = sum(weights[g] for g in matched)
            rows.append({
                "movie": movie,
                "score": affinity * mean,
                "affinity": affinity,
                "mean": mean,
                "count": count,
                "matched_genres": matched,
            })

        rows.sort(key=lambda row: (-row["score"], -row["count"], row["movie"].title.casefold()))
        return rows[:top_n]

    @staticmethod
    def explain(rec):
    #Một câu giải thích vì sao phim được gợi ý
        genres = ", ".join(rec["matched_genres"])
        return f"Suitable for {genres}; {rec['mean']:.2f} average rating from {rec['count']} ratings"


if __name__ == "__main__":
    from src.config import load_config
    from src.loaders import load_genres, load_movies, load_ratings
    from src.rating_store import RatingStore

    config, warnings = load_config()
    for w in warnings:
        print("Warning:", w)

    data_dir = config["data_dir"]
    genre_names = load_genres(f"{data_dir}/u.genre")
    movies, _ = load_movies(f"{data_dir}/u.item", genre_names)
    ratings, _ = load_ratings(f"{data_dir}/u.data",
                              config["min_rating_value"], config["max_rating_value"])
    store = RatingStore(movies, ratings)
    service = RecommendationService(store, config)

    for user_id in (1, 99999):
        profile = service.user_profile(user_id)
        if profile is None:
            print(f"User {user_id}: does not exist or has not rated any movies.\n")
            continue

        print(f"User {user_id}: {profile['rating_count']} ratings, "
              f"average rating {profile['mean_rating']:.3f}")
        print("  Favorite genres:",
              ", ".join(f"{g} ({n} movies)" for g, n in profile["favorite_genres"]))
        print(f"  Recommended top {config['recommend_top_n']}:")
        for rank, rec in enumerate(service.recommend(user_id), start=1):
            print(f"  {rank:>2}. {rec['movie'].title_with_year()} "
                  f"[rating {rec['score']:.2f}] - {service.explain(rec)}")
        print()