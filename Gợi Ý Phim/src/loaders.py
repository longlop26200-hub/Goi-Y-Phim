import re

from src.models import Movie, Rating

YEAR_PATTERN = re.compile(r'\((\d{4})\)$')

def load_genres(genres_file):
    by_index = {}
    with open(genres_file, encoding="latin-1") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            name, _, index = line.partition("|")
            by_index[int(index)] = name
    return [by_index[i] for i in sorted(by_index)]

#split the year from the title, if there is one
def split_title_year(title):
    match = YEAR_PATTERN.search(title)
    if match:
        year = int(match.group(1))
        title = title[:match.start()].strip()
    else:
        year = None
    return title, year

def load_movies(item_path, genre_names):
    movies = {}
    skipped = []
    expected_columns = 5 + len(genre_names)  #the first 5 columns plus the genre columns

    with open(item_path, encoding="latin-1") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.rstrip("\r\n")
            if not line.strip():
                continue

            parts = line.split("|")
            if len(parts) != expected_columns:
                skipped.append((line_no, "wrong number of columns"))
                continue

            try:
                movie_id = int(parts[0])
            except ValueError:
                skipped.append((line_no, "movie id is not a number"))
                continue

            title, year = split_title_year(parts[1])
            flags = parts[5:]
            genres = [name for name, flag in zip(genre_names, flags) if flag == "1"]

            movies[movie_id] = Movie(title, movie_id, year, genres)

    return movies, skipped

def load_ratings(data_path, min_rating=1, max_rating=5):
    ratings = []
    skipped = []

    with open(data_path, encoding="latin-1") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.rstrip("\r\n")
            if not line.strip():
                continue

            parts = line.split("\t")
            if len(parts) != 4:
                skipped.append((line_no, "wrong number of columns"))
                continue

            try:
                user_id = int(parts[0])
                movie_id = int(parts[1])
                value = int(parts[2])
                timestamp = int(parts[3])
            except ValueError:
                skipped.append((line_no, "invalid data"))
                continue

            if not (min_rating <= value <= max_rating):
                skipped.append((line_no, "rating value outside the allowed range"))
                continue

            ratings.append(Rating(user_id, movie_id, value, timestamp))

    return ratings, skipped

if __name__ == "__main__":
    genre_names = load_genres("data/ml-100k/u.genre")
    movies, skipped_movies = load_movies("data/ml-100k/u.item", genre_names)
    ratings, skipped_ratings = load_ratings("data/ml-100k/u.data")

    print(f"Loaded {len(movies)} movies, skipped {len(skipped_movies)} lines")
    print(f"Loaded {len(ratings)} ratings, skipped {len(skipped_ratings)} lines")
    print(movies[1])  
    print(ratings[0])
