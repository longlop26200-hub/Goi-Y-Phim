from src.cli import run_cli
from src.config import load_config
from src.loaders import load_genres, load_movies, load_ratings
from src.rating_store import RatingStore
from src.recommender import RecommendationService

def main():
    config, warnings = load_config()
    for w in warnings:
        print("Cảnh báo:", w)
    
    data_dir = config["data_dir"]
    try:
        genre_names = load_genres(f"{data_dir}/u.genre")
        movies, skipped_movies = load_movies(f"{data_dir}/u.item", genre_names)
        ratings, skipped_ratings = load_ratings(f"{data_dir}/u.data",
                                        config["min_rating_value"],
                                        config["max_rating_value"])
        
    except FileNotFoundError as e:
        print(f"Lỗi không tìm thấy file dữ liệu: {e.filename}")
        print("Vui lòng kiểm tra lại đường dẫn dữ liệu trong config.")
        return
    

    print(f"Đã tải {len(movies)} phim, bỏ qua {len(skipped_movies)} dòng.")
    print(f"Đã tải {len(ratings)} rating, bỏ qua {len(skipped_ratings)} dòng.")
        
    store = RatingStore(movies, ratings)
    recommender = RecommendationService(store, config)
    run_cli(store, recommender, config)
    
if __name__ == "__main__":
    main()