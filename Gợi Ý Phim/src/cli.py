from src.analytics import search_movies, top_movies

MENU = """
===== MOVIE RATINGS EXPLORER =====
 1. Search movies (keyword, year, genre)
 2. Top movies by average rating
 3. User profile
 4. Movie recommendations
 0. Exit
"""

def ask_int(prompt):
    while True:
        text = input(prompt).strip()
        if not text:
            return None
        try:
            return int(text)
        except ValueError:
            print("Please enter an integer (or leave blank to skip)")

def ask_genre(all_genres):
    while True:
        text = input("Genre (blank = skip, type ? to see the list): ").strip()
        if not text:
            return None
        if text == "?":
            print("Genres:", ", ".join(all_genres))
            continue
        match = next((g for g in all_genres if g.casefold() == text.casefold()), None)
        if match:
            return match
        print(f"There is no genre '{text}'. Type ? to see the list")

#One line describing a movie with its rating stats (movies with no ratings are still shown)
def format_movie_line(store, movie):
    count = store.movie_rating_count(movie.movie_id)
    if count:
        stats = f"{count} ratings, avg {store.movie_mean(movie.movie_id):.2f}"
    else:
        stats = "no ratings yet"
    return f"{movie} | {stats}"


def action_search(store, config, all_genres):
    keyword = input("Keyword in movie title (blank = skip): ").strip()
    year_from = ask_int("From year (blank = skip): ")
    year_to = ask_int("To year (blank = skip): ")
    genre = ask_genre(all_genres)

    results, total = search_movies(store, keyword, year_from, year_to, genre,
                                   max_results=config["search_max_results"])
    if total == 0:
        print("\nNo matching movies found")
        return

    print()
    for i, movie in enumerate(results, start=1):
        print(f"{i:>3}. {format_movie_line(store, movie)}")
    print(f"\nShowing {len(results)}/{total} movies")


def action_top(store, config, all_genres):
    genre = ask_genre(all_genres)
    min_ratings = config["min_ratings_for_top"]
    top_n = config["top_n"]

    rows = top_movies(store, min_ratings, top_n, genre=genre)
    title = f"Top {top_n} movies" + (f" in genre {genre}" if genre else "")
    print(f"\n{title} (only movies with at least {min_ratings} ratings):")
    if not rows:
        print(" No movies meet the requirements")
        return
    for rank, (movie, count, mean) in enumerate(rows, start=1):
        print(f"{rank:>3}. {mean:.3f} ({count} ratings) - {movie.title_with_year()}")


def action_profile(service):
    user_id = ask_int("Enter user ID (blank to go back): ")
    if user_id is None:
        return

    profile = service.user_profile(user_id)
    if profile is None:
        print(f"\nUser {user_id} was not found or has not rated any movies")
        return

    print(f"\nUser {user_id}")
    print(f"Number of ratings: {profile['rating_count']}")
    print(f"Average rating: {profile['mean_rating']:.3f}")
    print("Favorite genres:",
          ", ".join(f"{g} ({n} movies)" for g, n in profile["favorite_genres"]))


def action_recommend(service, config):
    user_id = ask_int("Enter user ID (blank to go back): ")
    if user_id is None:
        return

    recs = service.recommend(user_id)
    if not recs:
        print(f"\nCannot recommend for user {user_id} (user does not exist, "
              f"has not rated any movies, or there are no suitable movies)")
        return

    print(f"\n{len(recs)} movie recommendations for user {user_id}:")
    for rank, rec in enumerate(recs, start=1):
        print(f"{rank:>3}. {rec['movie'].title_with_year()} [score {rec['score']:.2f}]")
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
            choice = input("Choose an option: ").strip()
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

    print("Goodbye")
