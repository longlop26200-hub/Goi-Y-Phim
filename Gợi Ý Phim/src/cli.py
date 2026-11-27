from src.analytics import search_movies, top_movies

MENU = """
===== MOVIE RATINGS EXPLORER =====
 1. Tìm phim (từ khóa, năm, thể loại)
 2. Top phim theo điểm trung bình
 3. Hồ sơ người dùng
 4. Gợi ý phim 
 0. Thoát
"""

#Hỏi một số nguyên. Bỏ trống -> None. Nhập sai -> hỏi lại, không crash.
def ask_int(prompt):
    while True:
        text = input(prompt).strip()
        if not text:
            return None
        try:
            return int(text)
        except ValueError:
            print("Vui lòng nhập một số nguyên (hoặc bỏ trống để bỏ qua).")

#Hỏi thể loại. Bỏ trống thì thành None. Gõ ? để xem danh sách. Tên sai thì hỏi lại.
def ask_genre(all_genres):
    while True:
        text = input("Thể loại (bỏ trống = bỏ qua, gõ ? để xem danh sách): ").strip()
        if not text:
            return None
        if text == "?":
            print("Các thể loại:", ", ".join(all_genres))
            continue
        match = next((g for g in all_genres if g.casefold() == text.casefold()), None)
        if match:
            return match
        print(f"Không có thể loại '{text}'. Gõ ? để xem danh sách.")

#Một dòng mô tả phim kèm thống kê rating (phim chưa có rating vẫn hiển thị được).
def format_movie_line(store, movie):
    count = store.movie_rating_count(movie.movie_id)
    if count:
        stats = f"{count} rating, TB {store.movie_mean(movie.movie_id):.2f}"
    else:
        stats = "chưa có rating"
    return f"{movie} | {stats}"


def action_search(store, config, all_genres):
    keyword = input("Từ khóa trong tên phim (bỏ trống = bỏ qua): ").strip()
    year_from = ask_int("Từ năm (bỏ trống = bỏ qua): ")
    year_to = ask_int("Đến năm (bỏ trống = bỏ qua): ")
    genre = ask_genre(all_genres)

    results, total = search_movies(store, keyword, year_from, year_to, genre,
                                   max_results=config["search_max_results"])
    if total == 0:
        print("\nKhông tìm thấy phim nào phù hợp.")
        return

    print()
    for i, movie in enumerate(results, start=1):
        print(f"{i:>3}. {format_movie_line(store, movie)}")
    print(f"\nHiển thị {len(results)}/{total} phim.")


def action_top(store, config, all_genres):
    genre = ask_genre(all_genres)
    min_ratings = config["min_ratings_for_top"]
    top_n = config["top_n"]

    rows = top_movies(store, min_ratings, top_n, genre=genre)
    title = f"Top {top_n} phim" + (f" thể loại {genre}" if genre else "")
    print(f"\n{title} (chỉ tính phim có ít nhất {min_ratings} rating):")
    if not rows:
        print(" Không có phim nào đủ yêu cầu.")
        return
    for rank, (movie, count, mean) in enumerate(rows, start=1):
        print(f"{rank:>3}. {mean:.3f} ({count} rating) - {movie.title_with_year()}")


def action_profile(service):
    user_id = ask_int("Nhập user ID (bỏ trống để quay lại): ")
    if user_id is None:
        return

    profile = service.user_profile(user_id)
    if profile is None:
        print(f"\nKhông tìm thấy user {user_id} hoặc user chưa chấm phim nào.")
        return

    print(f"\nUser {user_id}")
    print(f"Số rating: {profile['rating_count']}")
    print(f"Điểm trung bình: {profile['mean_rating']:.3f}")
    print("Thể loại yêu thích:",
          ", ".join(f"{g} ({n} phim)" for g, n in profile["favorite_genres"]))


def action_recommend(service, config):
    user_id = ask_int("Nhập user ID (bỏ trống để quay lại): ")
    if user_id is None:
        return

    recs = service.recommend(user_id)
    if not recs:
        print(f"\nKhông thể gợi ý cho user {user_id} (user không tồn tại, "
              f"chưa chấm phim nào, hoặc không có phim phù hợp).")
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
            choice = input("Chọn chức năng: ").strip()
            if choice == "0":
                break
            action = actions.get(choice)
            if action is None:
                print("Lựa chọn không hợp lệ, hãy nhập một số trong menu.")
                continue
            action()
        except (KeyboardInterrupt, EOFError):
            print()
            break

    print("Tạm biệt!")