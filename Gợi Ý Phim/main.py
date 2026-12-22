from src.cli import run_cli
from src.config import load_config
from src.loaders import load_genres, load_movies, load_ratings
from src.rating_store import RatingStore
from src.recommender import RecommendationService

def main():
    config, warnings = load_config()
    for w in warnings:
        print("Warning:", w)
    
    data_dir = config["data_dir"]
    try:
        genre_names = load_genres(f"{data_dir}/u.genre")
        movies, skipped_movies = load_movies(f"{data_dir}/u.item", genre_names)
        ratings, skipped_ratings = load_ratings(f"{data_dir}/u.data",
                                        config["min_rating_value"],
                                        config["max_rating_value"])
        
    except FileNotFoundError as e:
        print(f"Error: Data file not found: {e.filename}")
        print("Please double-check the data path in the config.")
        return
    

    print(f"Loaded {len(movies)} movies, skipped {len(skipped_movies)} lines")
    print(f"Loaded {len(ratings)} ratings, skipped {len(skipped_ratings)} lines")
        
    store = RatingStore(movies, ratings)
    recommender = RecommendationService(store, config)
    run_cli(store, recommender, config)
    
if __name__ == "__main__":
    main()