import datetime
import math
import os
import sys 

from src.config import load_config
from src.loaders import load_genres, load_movies, load_ratings
from src.rating_store import RatingStore

#Nap du lieu de tinh tay
MANUAL_SETUP = ('$d = Import-Csv -Path data\\ml-100k\\u.data -Delimiter "`t" '
                '-Header user,movie,rating,time')

CHECKS = [
    ("Tổng số rating", "$d.Count",
     100000, lambda s: s.rating_count),
    ("Số user khác nhau", "($d.user | Select-Object -Unique).Count",
     943, lambda s: len(s.user_ids())),
    ("Số phim", "(Get-Content data\\ml-100k\\u.item).Count",
     1682, lambda s: len(s.movies)),
    ("Điểm trung bình toàn bộ", "($d | Measure-Object -Property rating -Average).Average",
     3.52986, lambda s: s.global_mean()),
    ("Số rating của phim 1 (Toy Story)", '($d | Where-Object { $_.movie -eq "1" }).Count',
     452, lambda s: s.movie_rating_count(1)),
    ("Điểm trung bình của phim 1",
     '($d | Where-Object { $_.movie -eq "1" } | Measure-Object -Property rating -Average).Average',
     3.8783185840708, lambda s: s.movie_mean(1)),
    ("Số rating có điểm 5", '($d | Where-Object { $_.rating -eq "5" }).Count',
     21201, lambda s: s.rating_distribution()[5]),
]

def fmt(value):
    if value is None:
        return "None"
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)

def is_match(manual, program):
    if program is None:
        return False
    if isinstance(manual, float) or isinstance(program, float):
        return math.isclose(manual, program, rel_tol=0, abs_tol=1e-9)
    return manual == program 

def run_validation(store, checks):
    """Trả về (list các dòng kết quả, số mục khớp)"""
    rows = []
    passed = 0
    for index, (name, how, manual, getter) in enumerate(checks, start=1):
        program = getter(store)
        ok = is_match(manual, program)
        passed += ok
        rows.append((index, name, how, manual, program, ok))
    return rows, passed


def build_report(rows, passed, data_dir):
    lines = [
        "BÁO CÁO KIỂM CHỨNG - Movie Ratings Explorer",
        f"Ngày chạy: {datetime.date.today().isoformat()}",
        f"Dữ liệu: {data_dir} (MovieLens 100K)",
        "",
        f"{'#':>2}  {'Giá trị kiểm tra':<36}{'Tính tay':>14}  {'Chương trình':>14}  Kết quả",
        "-" * 82,
    ]
    for index, name, _how, manual, program, ok in rows:
        status = "PASS" if ok else "FAIL"
        lines.append(f"{index:>2}  {name:<36}{fmt(manual):>14}  {fmt(program):>14}  {status}")
    lines += [
        "-" * 82,
        f"Tổng kết: {passed}/{len(rows)} giá trị khớp.",
        "",
        "Cách tính tay (PowerShell, trực tiếp từ file gốc, không dùng code của chương trình):",
        f"  {MANUAL_SETUP}",
    ]
    for index, name, how, _manual, _program, _ok in rows:
        lines.append(f"  {index}. {name}: {how}")
    return "\n".join(lines)


def main():
    config, warnings = load_config()
    for w in warnings:
        print("Cảnh báo:", w)

    data_dir = config["data_dir"]
    genre_names = load_genres(f"{data_dir}/u.genre")
    movies, _ = load_movies(f"{data_dir}/u.item", genre_names)
    ratings, _ = load_ratings(f"{data_dir}/u.data",
                              config["min_rating_value"], config["max_rating_value"])
    store = RatingStore(movies, ratings)

    rows, passed = run_validation(store, CHECKS)
    report = build_report(rows, passed, data_dir)
    print(report)

    os.makedirs("outputs", exist_ok=True)
    path = os.path.join("outputs", "validation_report.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(f"\nĐã lưu báo cáo: {path}")

    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
