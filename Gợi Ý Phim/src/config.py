import json

DEFAULT_CONFIG = {
    "data_dir": "data/ml-100k" ,    #folder containing u.data, u.item, u.genre
    "min_rating_value": 1,          #lowest valid rating
    "max_rating_value": 5,          #highest valid rating
    "min_ratings_for_top": 50,      #minimum ratings a movie needs to be ranked
    "top_n": 10,                    #number of movies shown in the ranking
    "search_max_results": 20,       #maximum number of search results
    "favorite_genres_count": 3,     #number of favorite genres shown in a user profile
    "recommend_min_ratings": 30,    #minimum ratings a movie needs to be recommended
    "recommend_top_n": 10,          #number of recommended movies returned
}


def load_config(path="config.json"):
    """Read the JSON config file

    Returns (config, warnings):
    - config: dict with every key (missing or invalid keys use the default value)
    - warnings: list of warnings (empty if everything is fine)
    This function never raises an error because of a problem with the config file
    """
    config = dict(DEFAULT_CONFIG)
    warnings = []

    try:
        #utf-8-sig also reads files with a BOM (some Windows editors add one)
        with open(path, encoding="utf-8-sig") as f:
            user_config = json.load(f)
    except FileNotFoundError:
        warnings.append(f"{path} not found, using the default configuration")
        return config, warnings
    except json.JSONDecodeError as e:
        warnings.append(f"File {path} is not valid JSON ({e}), using the default configuration")
        return config, warnings

    if not isinstance(user_config, dict):
        warnings.append(f"File {path} must be a JSON object {{...}}, using the default configuration")
        return config, warnings

    for key, value in user_config.items():
        if key not in DEFAULT_CONFIG:
            warnings.append(f"Ignoring unknown key: '{key}'")
            continue

        default = DEFAULT_CONFIG[key]
        if isinstance(value, bool) or not isinstance(value, type(default)):
            warnings.append(f"Value of '{key}' has the wrong type, using default {default!r}")
            continue
        if isinstance(value, int) and value < 1:
            warnings.append(f"Value of '{key}' must be >= 1, using default {default!r}")
            continue

        config[key] = value

    if config["min_rating_value"] > config["max_rating_value"]:
        warnings.append("min_rating_value is greater than max_rating_value, using defaults 1 and 5")
        config["min_rating_value"] = DEFAULT_CONFIG["min_rating_value"]
        config["max_rating_value"] = DEFAULT_CONFIG["max_rating_value"]

    return config, warnings


if __name__ == "__main__":
    cfg, warns = load_config()
    for key, value in cfg.items():
        print(f"{key} = {value!r}")
    for w in warns:
        print("Warning:", w)
