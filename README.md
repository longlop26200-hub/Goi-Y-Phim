# Movie Ratings Explorer and Recommendation Baseline

A small offline CLI app that explores the MovieLens 100K dataset (100000 ratings from 943 users on 1682 movies) and recommends movies with a simple rule 

This project does not use machine learning. The goal is to load messy data safely, index it, aggregate it, filter it, and explain the results

# What it can do

| Feature | Description |
|---|---|
| Search movies | Find movies by title keyword, then filter by release year and genre |
| Top movies | Rank movies by average rating, but only if they have enough ratings |
| User profile | Show a user's rating count, average rating and favorite genres |
| Recommendations | Suggest unseen movies using a rule based on the user's favorite genres |
| Charts | Save 3 charts as PNG files |
| Validation | Compare values we calculated by hand with the program's output |

The menu looks like this:
```
===== MOVIE RATINGS EXPLORER =====
 1. Search movies (keyword, year, genre)
 2. Top movies by average rating
 3. User profile
 4. Recommend movies for a user
 0. Exit
```

## Requirements

- Python 3.11 or newer (we used Python 3.14)
- NumPy and Matplotlib

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy matplotlib
```

If PowerShell says running scripts is disabled, run this once and activate again

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### Getting the dataset

Download `ml-100k.zip` (about 5 MB) from the official page: https://grouplens.org/datasets/movielens/100k/

Put it in the `data` folder and extract it

```powershell
Expand-Archive -Path data\ml-100k.zip -DestinationPath data
```

Please keep the original `data\ml-100k.zip` and the original `README` inside `data\ml-100k`, because the assignment asks us to keep the raw data. If PowerShell shows an SSL certificate error when downloading by command, just download it with a browser instead. Do not open the ZIP file in a text editor, because it can corrupt the file

## How to run

Always run from the project root with the virtual environment turned on

```powershell
python main.py                                  # main menu
python -m src.plots                             # draw the charts only
python -m tests.validate                        # validation report
python -m unittest tests.test_edge_cases -v     # unit tests
```

Do not use the run button (the triangle) in VS Code for files inside `src` or `tests`. It runs the file from the wrong folder and you get `No module named 'src'`

## Project structure

```
Recommend film/
├── main.py                 # entry point
├── config.json             # settings we can change
├── data/
│   ├── ml-100k.zip         # original file, untouched
│   └── ml-100k/            # extracted dataset (with its original README)
├── src/
│   ├── models.py           # Movie and Rating classes
│   ├── loaders.py          # reads u.genre, u.item, u.data and skips bad lines
│   ├── rating_store.py     # RatingStore: indexes by user and by movie, statistics
│   ├── config.py           # reads config.json with default values
│   ├── analytics.py        # search, filters, top movies
│   ├── recommender.py      # RecommendationService: user profile and the rule
│   ├── plots.py            # 3 Matplotlib charts
│   └── cli.py              # command-line menu
├── tests/
│   ├── validate.py         # validation report (hand-calculated values)
│   └── test_edge_cases.py  # unit tests for error cases
└── outputs/                # PNG charts and validation_report.txt
```

## Configuration (`config.json`)

| Key | Default | Meaning |
|---|---|---|
| `data_dir` | `data/ml-100k` | Folder with `u.data`, `u.item` and `u.genre` |
| `min_rating_value` | 1 | Lowest valid rating |
| `max_rating_value` | 5 | Highest valid rating (rows outside the range are skipped) |
| `min_ratings_for_top` | 50 | Minimum number of ratings for a movie to enter the top list |
| `top_n` | 10 | How many movies the top list shows |
| `search_max_results` | 20 | Maximum number of search results shown |
| `favorite_genres_count` | 3 | How many favorite genres appear in a user profile |
| `recommend_min_ratings` | 30 | Minimum ratings for a movie to be recommended |
| `recommend_top_n` | 10 | How many movies we recommend |

If the file is missing, has invalid JSON, or has a value of the wrong type, the program does **not** stop. It prints a warning and uses the default values

## About the data

- `u.data` is separated by **tabs** with these columns: user id, movie id, rating (1-5), timestamp
- `u.item` is separated by the **`|`** character and encoded in **latin-1**. The first 5 columns are id, title, release date, video release date and IMDb link, followed by 19 genre flags (0 or 1). The release year is taken from the end of the title, for example `Toy Story (1995)`
- `u.genre` lists the 19 genre names in the same order as the flag columns in `u.item`

## Recommendation rule (no machine learning)

The rule is *popularity weighted by the user's favorite genres*

1. A user's **favorite genres** are the genres they rated the most movies in
2. The **weight** of a genre is the number of movies the user rated in that genre divided by the total number of movies the user rated
3. For every **unseen** movie with at least `recommend_min_ratings` ratings, we calculate:
   - match = sum of the weights of the favorite genres the movie belongs to
   - score = match × the movie's average rating
4. We keep the highest scores. If two movies tie, the one with more ratings goes first

Every recommendation comes with a reason (matched genres, average rating, number of ratings). Limits of the rule: it only counts movies per genre and ignores whether the user rated them high or low, and a user with no ratings cannot get recommendations

## Error handling

The program does not crash in these cases

- Unknown user ID: it says the user was not found
- Movie with no ratings: it shows "no ratings yet" and leaves it out of the top list
- Malformed data row (wrong number of columns, value that is not a number, rating out of range, blank line): it skips the row and counts how many were skipped
- Rating for a movie that is not in `u.item`: it is kept separately and not used in the indexes
- Wrong menu input (a year that is not a number, an unknown genre, an option outside the menu): it asks again

## Charts

Run `python -m src.plots` and the images are saved in `outputs`

1. `rating_distribution.png`: how many ratings each score (1-5) has
2. `ratings_per_genre.png`: number of ratings per genre (a movie with several genres counts for each of them, so the total is bigger than 100,000)
3. `top_movies.png`: top movies by average rating, only movies with enough ratings

## Validation

`python -m tests.validate` compares values we **calculated by hand in PowerShell directly from the raw files** (without using our program's code) with the values the program produces. The table is saved to `outputs/validation_report.txt`

| # | Value | By hand | Program | Result |
|---|---|---|---|---|
| 1 | Total ratings | 100000 | 100000 | PASS |
| 2 | Distinct users | 943 | 943 | PASS |
| 3 | Number of movies | 1682 | 1682 | PASS |
| 4 | Overall average rating | 3.529860 | 3.529860 | PASS |
| 5 | Ratings of movie 1 (Toy Story) | 452 | 452 | PASS |
| 6 | Average rating of movie 1 | 3.878319 | 3.878319 | PASS |
| 7 | Number of 5-star ratings | 21201 | 21201 | PASS |

The PowerShell commands we used for each value are written in `outputs/validation_report.txt`

## Tests

`python -m unittest tests.test_edge_cases -v` runs the unit tests on a tiny dataset we made ourselves, so it does not need the MovieLens files. It covers bad data rows, unknown users, movies with no ratings, an empty store, the minimum rating threshold, year and genre filters, the recommendation rule, and broken config files. Every test should say `OK`

## Team

| Member | Part | Main files |
|---|---|---|
| (name) | Dataset, environment, config file | `config.json`, `src/config.py` |
| (name) | Loaders and indexes | `src/models.py`, `src/loaders.py`, `src/rating_store.py` |
| (name) | Analytics, search, profile, recommendation rule | `src/analytics.py`, `src/recommender.py` |
| (name) | Charts, tests, documentation, menu | `src/plots.py`, `src/cli.py`, `tests/`, `README.md` |

## Data source

MovieLens 100K is provided by GroupLens Research (University of Minnesota). The terms of use are in the `README` that comes with the dataset. When citing: F. Maxwell Harper and Joseph A. Konstan, *The MovieLens Datasets: History and Context*, ACM Transactions on Interactive Intelligent Systems 5(4), 2015
