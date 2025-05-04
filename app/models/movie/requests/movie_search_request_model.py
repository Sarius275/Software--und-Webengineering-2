class MovieSearchRequestModel:
    def __init__(self, title: str, offset: int = 0, limit: int = 9):
        self.title = title
        self.offset = offset
        self.limit = limit
