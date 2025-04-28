class MovieResponseModel:
    def __init__(
        self, movie_id: int, title: str, description: str, streaming_availability: list
    ):
        self.streaming_availability = streaming_availability
        self.description = description
        self.title = title
        self.movie_id = movie_id
