from src.analytics import search_movies, top_movies

MENU = """
===== MOVIE RATINGS EXPLORER =====
 1. Looking for movies (keywords, year of release, genre).
 2. Top-rated movies based on average score. 
 3. User profile
 4. Movie recommendations
 0. Exit
"""

#Hỏi một số nguyên
#Bỏ trống ra None
#Nhập sai thì hỏi lại
def ask_int(prompt):
    while True:
        text = input(prompt).strip()
        if not text:
            return None
        try:
            return int(text)
        except ValueError:
            print("Please enter an integer (or leave blank to skip)")

#Hỏi thể loại, bỏ trống thì thành None
#Gõ ? để xem danh sách, tên sai thì hỏi lại
def ask_genre(all_genres):
    while True:
        text = input("Genre (leave blank to skip, type ? to see list): ").strip()
        if not text:
            return None
        if text == "?":
            print("Available genres:", ", ".join(all_genres))
            continue
        match = next((g for g in all_genres if g.casefold() == text.casefold()), None)
        if match:
            return match
        print(f"Genre '{text}' not found. Type ? to see the list.")

#Một dòng mô tả phim kèm thống kê rating (phim chưa có rating vẫn hiển thị được)
def format_movie_line(store, movie):
    count = store.movie_rating_count(movie.movie_id)
    if count:
        stats = f"{count} rating, TB {store.movie_mean(movie.movie_id):.2f}"
    else:
        stats = "no rating yet"
    return f"{movie} | {stats}"


def action_search(store, config, all_genres):
    keyword = input("Keywords in the movie title (leave = to ignore): ").strip()
    year_from = ask_int("From year (leave = to skip): ")
    year_to = ask_int("To year (leave = to skip): ")
    genre = ask_genre(all_genres)

    results, total = search_movies(store, keyword, year_from, year_to, genre,
                                   max_results=config["search_max_results"])
    if total == 0:
        print("\nNo movies found matching the criteria")
        return

    print()
    for i, movie in enumerate(results, start=1):
        print(f"{i:>3}. {format_movie_line(store, movie)}")
    print(f"\nDisplaying {len(results)}/{total} movies")


def action_top(store, config, all_genres):
    genre = ask_genre(all_genres)
    min_ratings = config["min_ratings_for_top"]
    top_n = config["top_n"]

    rows = top_movies(store, min_ratings, top_n, genre=genre)
    title = f"Top {top_n} movies" + (f" in genre {genre}" if genre else "")
    print(f"\n{title} (only including movies with at least {min_ratings} ratings):")
    if not rows:
        print(" No movies found matching the criteria")
        return
    for rank, (movie, count, mean) in enumerate(rows, start=1):
        print(f"{rank:>3}. {mean:.3f} ({count} rating) - {movie.title_with_year()}")


def action_profile(service):
    user_id = ask_int("Enter user ID (leave blank to go back): ")
    if user_id is None:
        return

    profile = service.user_profile(user_id)
    if profile is None:
        print(f"\nUser {user_id} not found or has not rated any movies")
        return

    print(f"\nUser {user_id}")
    print(f"Number of ratings: {profile['rating_count']}")
    print(f"Average rating: {profile['mean_rating']:.3f}")
    print("Favorite genres:",
          ", ".join(f"{g} ({n} movies)" for g, n in profile["favorite_genres"]))


def action_recommend(service, config):
    user_id = ask_int("Enter user ID (leave blank to go back): ")
    if user_id is None:
        return

    recs = service.recommend(user_id)
    if not recs:
        print(f"\nCannot recommend for user {user_id} (user not found, "
              f"has not rated any movies, or no suitable movies)")
        return

    print(f"\nGợi ý {len(recs)} phim cho user {user_id}:")
    for rank, rec in enumerate(recs, start=1):
        print(f"{rank:>3}. {rec['movie'].title_with_year()} [điểm {rec['score']:.2f}]")
        print(f"       {service.explain(rec)}")


def run_cli(store, service, config):
    all_genres = sorted({g for movie in store.movies.values() for g in movie.genres})
    actions = {
        "1": lambda: action_search(store, config, all_genres),
        "2": lambda: action_top(store, config, all_genres),
        "3": lambda: action_profile(service),
        "4": lambda: action_recommend(service, config),
    }

    while True:
        print(MENU)
        try:
            choice = input("Select function: ").strip()
            if choice == "0":
                break
            action = actions.get(choice)
            if action is None:
                print("Invalid choice, please enter a number from the menu")
                continue
            action()
        except (KeyboardInterrupt, EOFError):
            print()
            break

    print("Goodbye!")