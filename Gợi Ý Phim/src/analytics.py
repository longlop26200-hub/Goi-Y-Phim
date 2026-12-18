#Tìm phim theo từ khóa 
def search_movies(store, keyword="", year_from=None, year_to=None, genre=None, max_results=20):   
    keyword = keyword.strip().casefold()
    results = []

    for movie in store.movies.values():
        if keyword and keyword not in movie.title.casefold():
            continue

        if year_from is not None or year_to is not None:
            if movie.year is None:
                continue
            if year_from is not None and movie.year < year_from:
                continue
            if year_to is not None and movie.year > year_to:
                continue

        if genre and not movie.has_genre(genre):
            continue

        results.append(movie)

    results.sort(key=lambda m: m.title.casefold())
    return results[:max_results], len(results)

#Top phim được đề xuất (dựa trên điểm trung bình, chỉ gồm phim đủ số rating tối thiểu)
def top_movies(store, min_ratings, top_n, genre=None):   
    rows = []

    for movie_id, (count, mean) in store.movie_stats().items():
        if count < min_ratings:
            continue
        movie = store.get_movie(movie_id)
        if movie is None:
            continue
        if genre and not movie.has_genre(genre):
            continue
        rows.append((movie, count, mean))

    rows.sort(key=lambda row: (-row[2], -row[1], row[0].title.casefold()))
    return rows[:top_n]


if __name__ == "__main__":
    from src.config import load_config
    from src.loaders import load_genres, load_movies, load_ratings
    from src.rating_store import RatingStore

    config, warnings = load_config()
    for w in warnings:
        print("Cảnh báo:", w)

    data_dir = config["data_dir"]
    genre_names = load_genres(f"{data_dir}/u.genre")
    movies, _ = load_movies(f"{data_dir}/u.item", genre_names)
    ratings, _ = load_ratings(f"{data_dir}/u.data",
                              config["min_rating_value"], config["max_rating_value"])
    store = RatingStore(movies, ratings)

    #Tìm theo từ khóa
    results, total = search_movies(store, "toy", max_results=config["search_max_results"])
    print(f"Tìm 'toy': {total} phim")
    for movie in results:
        print("  ", movie)

    #Lọc theo năm và thể loại (không dùng từ khóa)
    results, total = search_movies(store, "", year_from=1996, year_to=1996,
                                   genre="documentary", max_results=5)
    print(f"\nPhim Documentary năm 1996: {total} phim (hiển thị tối đa 5)")
    for movie in results:
        print("  ", movie)

    #Top phim, chỉ gồm phim đủ số rating tối thiểu
    min_ratings = config["min_ratings_for_top"]
    top_n = config["top_n"]
    print(f"\nTop {top_n} phim (ít nhất {min_ratings} rating):")
    for rank, (movie, count, mean) in enumerate(top_movies(store, min_ratings, top_n), start=1):
        print(f"{rank:>2}. {mean:.3f} ({count} rating) - {movie.title_with_year()}")