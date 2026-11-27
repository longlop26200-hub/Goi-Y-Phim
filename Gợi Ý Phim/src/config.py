import json

# Giá trị mặc định: dùng khi thiếu file, sai JSON, thiếu khóa hoặc sai kiểu dữ liệu
DEFAULT_CONFIG = {
    "data_dir": "data/ml-100k" ,     # thư mục chứa u.data, u.item, u.genre
    "min_rating_value": 1,          # điểm thấp nhất hợp lệ
    "max_rating_value": 5,          # điểm cao nhất hợp lệ
    "min_ratings_for_top": 50,      # phim cần ít nhất bấy nhiêu rating mới được xếp hạng
    "top_n": 10,                    # số phim hiển thị trong bảng xếp hạng
    "search_max_results": 20,       # số kết quả tối đa khi tìm kiếm
    "favorite_genres_count": 3,     # số thể loại yêu thích hiển thị trong hồ sơ user
    "recommend_min_ratings": 30,    # phim cần ít nhất bấy nhiêu rating mới được gợi ý
    "recommend_top_n": 10,          # số phim gợi ý trả về
}


def load_config(path="config.json"):
    """Đọc file cấu hình JSON.

    Trả về (config, warnings):
    - config: dict đầy đủ mọi khóa (khóa nào thiếu hoặc sai thì dùng giá trị mặc định)
    - warnings: list các cảnh báo (rỗng nếu mọi thứ ổn)
    Hàm này không bao giờ ném lỗi vì file cấu hình có vấn đề.
    """
    config = dict(DEFAULT_CONFIG)
    warnings = []

    try:
        # utf-8-sig đọc được cả file có BOM (một số trình soạn thảo trên Windows thêm BOM)
        with open(path, encoding="utf-8-sig") as f:
            user_config = json.load(f)
    except FileNotFoundError:
        warnings.append(f"Không tìm thấy {path}, dùng cấu hình mặc định.")
        return config, warnings
    except json.JSONDecodeError as e:
        warnings.append(f"File {path} sai định dạng JSON ({e}), dùng cấu hình mặc định.")
        return config, warnings

    if not isinstance(user_config, dict):
        warnings.append(f"File {path} phải là một đối tượng JSON {{...}}, dùng cấu hình mặc định.")
        return config, warnings

    for key, value in user_config.items():
        if key not in DEFAULT_CONFIG:
            warnings.append(f"Bỏ qua khóa không biết: '{key}'.")
            continue

        default = DEFAULT_CONFIG[key]
        # bool cũng là int trong Python nên phải loại riêng
        if isinstance(value, bool) or not isinstance(value, type(default)):
            warnings.append(f"Giá trị của '{key}' sai kiểu, dùng mặc định {default!r}.")
            continue
        if isinstance(value, int) and value < 1:
            warnings.append(f"Giá trị của '{key}' phải >= 1, dùng mặc định {default!r}.")
            continue

        config[key] = value

    if config["min_rating_value"] > config["max_rating_value"]:
        warnings.append("min_rating_value lớn hơn max_rating_value, dùng mặc định 1 và 5.")
        config["min_rating_value"] = DEFAULT_CONFIG["min_rating_value"]
        config["max_rating_value"] = DEFAULT_CONFIG["max_rating_value"]

    return config, warnings


if __name__ == "__main__":
    cfg, warns = load_config()
    for key, value in cfg.items():
        print(f"{key} = {value!r}")
    for w in warns:
        print("Cảnh báo:", w)