import json
import os
import tempfile
import unittest

from src.analytics import search_movies, top_movies
from src.config import DEFAULT_CONFIG, load_config
from src.loaders import load_movies, load_ratings
from src.models import Movie, Rating
from src.rating_store import RatingStore
from src.recommender import RecommendationService

GENRES = ["Comedy", "Drama"]


def write_file(folder, name, text):
    """Ghi một file tạm (newline='' để giữ nguyên \\r\\n nếu có)."""
    path = os.path.join(folder, name)
    with open(path, "w", encoding="latin-1", newline="") as f:
        f.write(text)
    return path


def make_store():
    """Bộ dữ liệu nhỏ, mọi kết quả đều tính tay được."""
    movies = {
        1: Movie(movie_id=1, title="Alpha", year=1990, genres=["Comedy"]),
        2: Movie(movie_id=2, title="Beta", year=1991, genres=["Drama"]),
        3: Movie(movie_id=3, title="Gamma", year=None, genres=["Comedy", "Drama"]),   # không có năm
        4: Movie(movie_id=4, title="Delta", year=1992, genres=["Comedy"]),            # không ai chấm
        5: Movie(movie_id=5, title="Epsilon", year=1993, genres=["Comedy"]),          # chỉ 1 rating
    }
    ratings = [
        Rating(1, 1, 5, 0), Rating(1, 2, 4, 0),
        Rating(2, 1, 4, 0), Rating(2, 2, 2, 0), Rating(2, 3, 5, 0),
        Rating(3, 1, 3, 0), Rating(3, 3, 1, 0),
        Rating(4, 5, 5, 0),
        Rating(5, 99, 3, 0),        # phim 99 không tồn tại trong danh sách phim
    ]
    return RatingStore(movies, ratings)


class LoaderTests(unittest.TestCase):
    def test_malformed_movie_rows_are_skipped(self):
        text = (
            "1|Alpha (1990)|01-Jan-1990||http://x|1|0\n"
            "2|No Year Movie|01-Jan-1990||http://x|0|1\n"
            "3|Too few columns|x\n"
            "abc|Bad Id (1991)|01-Jan-1991||http://x|1|0\n"
            "\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            movies, skipped = load_movies(write_file(folder, "u.item", text), GENRES)
        self.assertEqual(sorted(movies), [1, 2])
        self.assertEqual(len(skipped), 2)

    def test_title_year_and_genres_are_parsed(self):
        text = ("1|Alpha (1990)|01-Jan-1990||http://x|1|0\n"
                "2|No Year Movie|01-Jan-1990||http://x|0|1\n"
                "3|Ready to Wear (Pret-A-Porter) (1994)|01-Jan-1994||http://x|1|1\n")
        with tempfile.TemporaryDirectory() as folder:
            movies, _ = load_movies(write_file(folder, "u.item", text), GENRES)
        self.assertEqual((movies[1].title, movies[1].year, movies[1].genres), ("Alpha", 1990, ["Comedy"]))
        self.assertEqual((movies[2].title, movies[2].year, movies[2].genres), ("No Year Movie", None, ["Drama"]))
        self.assertEqual((movies[3].title, movies[3].year), ("Ready to Wear (Pret-A-Porter)", 1994))
        self.assertEqual(movies[3].genres, ["Comedy", "Drama"])

    def test_malformed_rating_rows_are_skipped(self):
        text = (
            "1\t1\t5\t100\n"
            "2\t1\t4\t100\n"
            "abc\t1\t3\t100\n"       # user id không phải số
            "1\t2\t0\t100\n"         # điểm 0 ngoài khoảng 1-5
            "1\t2\t6\t100\n"         # điểm 6 ngoài khoảng 1-5
            "1\t2\t3.5\t100\n"       # điểm không phải số nguyên
            "1\t2\n"                 # thiếu cột
            "\n"                     # dòng trống: bỏ qua, không tính là lỗi
            "3\t2\t3\t100\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            ratings, skipped = load_ratings(write_file(folder, "u.data", text))
        self.assertEqual(len(ratings), 3)
        self.assertEqual(len(skipped), 5)
        self.assertTrue(all(1 <= r.value <= 5 for r in ratings))

    def test_windows_line_endings(self):
        text = "1\t1\t5\t100\r\n2\t1\t4\t100\r\n"
        with tempfile.TemporaryDirectory() as folder:
            ratings, skipped = load_ratings(write_file(folder, "u.data", text))
        self.assertEqual((len(ratings), len(skipped)), (2, 0))

    def test_rating_range_comes_from_arguments(self):
        text = "1\t1\t8\t100\n"
        with tempfile.TemporaryDirectory() as folder:
            path = write_file(folder, "u.data", text)
            self.assertEqual(len(load_ratings(path)[0]), 0)
            self.assertEqual(len(load_ratings(path, 1, 10)[0]), 1)


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    def test_unknown_user(self):
        self.assertFalse(self.store.has_user(12345))
        self.assertEqual(self.store.get_user_ratings(12345), [])
        self.assertIsNone(self.store.user_mean(12345))

    def test_movie_without_ratings(self):
        self.assertEqual(self.store.movie_rating_count(4), 0)
        self.assertEqual(self.store.get_movie_ratings(4), [])
        self.assertIsNone(self.store.movie_mean(4))
        self.assertNotIn(4, self.store.movie_stats())

    def test_unknown_movie(self):
        self.assertIsNone(self.store.get_movie(999))
        self.assertEqual(self.store.movie_rating_count(999), 0)
        self.assertIsNone(self.store.movie_mean(999))

    def test_orphan_rating_is_isolated(self):
        self.assertEqual(len(self.store.orphan_ratings), 1)
        self.assertEqual(self.store.rating_count, 8)
        self.assertFalse(self.store.has_user(5))

    def test_empty_store(self):
        empty = RatingStore({}, [])
        self.assertIsNone(empty.global_mean())
        self.assertEqual(empty.rating_distribution(), {1: 0, 2: 0, 3: 0, 4: 0, 5: 0})
        self.assertEqual(empty.movie_stats(), {})
        self.assertEqual(empty.user_ids(), [])

    def test_hand_computed_values(self):
        self.assertEqual(self.store.rating_distribution(), {1: 1, 2: 1, 3: 1, 4: 2, 5: 3})
        self.assertAlmostEqual(self.store.global_mean(), 29 / 8)
        self.assertAlmostEqual(self.store.movie_mean(1), 4.0)


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    @staticmethod
    def ids(movies):
        return [m.movie_id for m in movies]

    def test_top_movies_respects_minimum_ratings(self):
        top = [m.movie_id for m, _, _ in top_movies(self.store, 2, 10)]
        self.assertEqual(top, [1, 2, 3])          # phim 5 (1 rating, điểm 5.0) bị loại
        top = [m.movie_id for m, _, _ in top_movies(self.store, 1, 10)]
        self.assertEqual(top, [5, 1, 2, 3])       # hạ ngưỡng xuống 1 thì phim 5 đứng đầu
        self.assertEqual(top_movies(self.store, 100, 10), [])
        self.assertEqual(len(top_movies(self.store, 1, 2)), 2)

    def test_search_with_no_match(self):
        self.assertEqual(search_movies(self.store, "khong-co-phim-nay"), ([], 0))

    def test_search_keyword_is_case_insensitive(self):
        results, total = search_movies(self.store, "ALPHA")
        self.assertEqual((self.ids(results), total), ([1], 1))

    def test_year_filter_excludes_movies_without_year(self):
        results, _ = search_movies(self.store, "", year_from=1990, year_to=1993)
        self.assertEqual(sorted(self.ids(results)), [1, 2, 4, 5])

    def test_genre_filter_is_case_insensitive(self):
        results, _ = search_movies(self.store, "", genre="drama")
        self.assertEqual(sorted(self.ids(results)), [2, 3])

    def test_max_results_limits_output_but_not_total(self):
        results, total = search_movies(self.store, "", max_results=2)
        self.assertEqual((len(results), total), (2, 5))


class RecommenderTests(unittest.TestCase):
    def setUp(self):
        self.store = make_store()
        config = {"favorite_genres_count": 2, "recommend_min_ratings": 1, "recommend_top_n": 5}
        self.service = RecommendationService(self.store, config)

    def test_unknown_user(self):
        self.assertIsNone(self.service.user_profile(12345))
        self.assertEqual(self.service.recommend(12345), [])

    def test_user_with_only_orphan_rating_has_no_profile(self):
        self.assertIsNone(self.service.user_profile(5))
        self.assertEqual(self.service.recommend(5), [])

    def test_profile_values(self):
        profile = self.service.user_profile(4)
        self.assertEqual(profile["rating_count"], 1)
        self.assertEqual(profile["favorite_genres"], [("Comedy", 1)])

    def test_recommendations_exclude_seen_and_unrated_movies(self):
        recs = self.service.recommend(4)
        ids = [r["movie"].movie_id for r in recs]
        self.assertEqual(ids, [1, 3])             # không có 5 (đã xem) và 4 (chưa ai chấm)

    def test_recommendations_never_include_watched_movies(self):
        seen = {r.movie_id for r in self.store.get_user_ratings(1)}
        for rec in self.service.recommend(1):
            self.assertNotIn(rec["movie"].movie_id, seen)


class ConfigTests(unittest.TestCase):
    def load(self, text=None):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "config.json")
            if text is not None:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            return load_config(path)

    def test_missing_file_uses_defaults(self):
        config, warnings = self.load(None)
        self.assertEqual(config, DEFAULT_CONFIG)
        self.assertTrue(warnings)

    def test_invalid_json_uses_defaults(self):
        config, warnings = self.load('{ "top_n": 10, }')
        self.assertEqual(config, DEFAULT_CONFIG)
        self.assertTrue(warnings)

    def test_wrong_type_falls_back_to_default_value(self):
        config, warnings = self.load(json.dumps({"top_n": "abc", "min_ratings_for_top": 7}))
        self.assertEqual(config["top_n"], DEFAULT_CONFIG["top_n"])
        self.assertEqual(config["min_ratings_for_top"], 7)
        self.assertTrue(warnings)

    def test_valid_override_has_no_warning(self):
        config, warnings = self.load(json.dumps({"top_n": 3}))
        self.assertEqual(config["top_n"], 3)
        self.assertEqual(warnings, [])


if __name__ == "__main__":
    unittest.main()