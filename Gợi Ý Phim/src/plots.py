import os
from collections import Counter

import matplotlib

matplotlib.use("Agg")  # chỉ lưu file ảnh, không mở cửa sổ -> không làm đứng menu
import matplotlib.pyplot as plt

from src.analytics import top_movies


def _save(fig, output_dir, filename):
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, filename)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_rating_distribution(store, output_dir="outputs", min_rating=1, max_rating=5):
    """Biểu đồ 1: có bao nhiêu rating cho từng mức điểm."""
    dist = store.rating_distribution(min_rating, max_rating)
    scores = list(dist.keys())
    counts = list(dist.values())

    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar([str(s) for s in scores], counts, color="#4C72B0")
    ax.set_title("Phân bố điểm rating")
    ax.set_xlabel("Điểm rating")
    ax.set_ylabel("Số lượng rating")
    for bar, count in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{count:,}",
                ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, max(max(counts, default=0), 1) * 1.1)
    return _save(fig, output_dir, "rating_distribution.png")


def plot_ratings_per_genre(store, output_dir="outputs"):
    """Biểu đồ 2: số lượt rating theo thể loại.
    Một phim thuộc nhiều thể loại sẽ được tính cho từng thể loại của nó."""
    counts = Counter()
    for movie_id, movie in store.movies.items():
        n = store.movie_rating_count(movie_id)
        for genre in movie.genres:
            counts[genre] += n

    items = sorted(counts.items(), key=lambda kv: kv[1])  # tăng dần để thanh dài nhất nằm trên cùng
    names = [name for name, _ in items]
    values = [value for _, value in items]

    fig, ax = plt.subplots(figsize=(8, 6))
    bars = ax.barh(names, values, color="#55A868")
    ax.set_title("Số lượt rating theo thể loại")
    ax.set_xlabel("Số lượt rating (phim nhiều thể loại được tính cho từng thể loại)")
    for bar, value in zip(bars, values):
        ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2, f" {value:,}",
                va="center", fontsize=8)
    ax.set_xlim(0, max(max(values, default=0), 1) * 1.15)
    return _save(fig, output_dir, "ratings_per_genre.png")


def plot_top_movies(store, min_ratings, top_n, output_dir="outputs"):
    """Biểu đồ 3: top phim theo điểm trung bình, CHỈ gồm phim đủ số rating tối thiểu."""
    rows = top_movies(store, min_ratings, top_n)
    rows = list(reversed(rows))  # để hạng 1 nằm trên cùng

    fig, ax = plt.subplots(figsize=(9, 5.5))
    if rows:
        labels = [f"{movie.title_with_year()} ({count})" for movie, count, _ in rows]
        means = [mean for _, _, mean in rows]
        bars = ax.barh(labels, means, color="#C44E52")
        for bar, mean in zip(bars, means):
            ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2, f" {mean:.2f}",
                    va="center", fontsize=9)
        ax.set_xlim(0, 5.5)
    else:
        ax.text(0.5, 0.5, "Không có phim nào đủ số rating tối thiểu",
                ha="center", va="center", transform=ax.transAxes)
    ax.set_title(f"Top {top_n} phim (ít nhất {min_ratings} rating)")
    ax.set_xlabel("Điểm trung bình (số trong ngoặc = số lượt rating)")
    return _save(fig, output_dir, "top_movies.png")


def save_all_plots(store, config, output_dir="outputs"):
    """Vẽ và lưu cả 3 biểu đồ. Trả về list đường dẫn các file đã lưu."""
    return [
        plot_rating_distribution(store, output_dir,
                                 config["min_rating_value"], config["max_rating_value"]),
        plot_ratings_per_genre(store, output_dir),
        plot_top_movies(store, config["min_ratings_for_top"], config["top_n"], output_dir),
    ]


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

    for path in save_all_plots(store, config):
        print("Đã lưu:", path)