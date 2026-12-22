class Movie:
    def __init__(self, title, movie_id, year=None, genres=None):
        self.title = title
        self.movie_id = movie_id
        self.year = year
        self.genres = [] if genres is None else genres

    def __str__(self):
        return f"{self.title} ({self.year}), ID: {self.movie_id}, Genres: {', '.join(self.genres)}"
    
    #Ktr phim co nam hay khong
    def title_with_year(self):
        year = self.year if self.year is not None else "No information available"
        return f"{self.title} ({year})"
    
    #Ktr phim co thuoc the loai hay khong
    def has_genre(self, genre):
        return genre.lower() in (g.lower() for g in self.genres)
    
    def __repr__(self):
        return f"Movie(title={self.title}, movie_id={self.movie_id}, year={self.year}, genres={self.genres})"
    
    #Chay chuoi phim co nam va the loai
    def __str__(self):
        genres = ", ".join(self.genres) if self.genres else "Unknown"
        return f"{self.title_with_year()} - {genres}"
    
class Rating:
    def __init__(self, user_id, movie_id, value, timestamp):
        self.user_id = user_id
        self.movie_id = movie_id
        self.value = value
        self.timestamp = timestamp

    def __repr__(self):
        return (f"{self.__class__.__name__}(user_id={self.user_id!r}, "
                f"movie_id={self.movie_id!r}, value={self.value!r}, "
                f"timestamp={self.timestamp!r})")
