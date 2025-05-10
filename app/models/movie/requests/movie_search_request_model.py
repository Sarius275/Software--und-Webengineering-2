from app.utils.enums import SearchType


class MovieSearchRequestModel:
    def __init__(
        self, value: str, search_type: SearchType, offset: int = 0, limit: int = 9
    ):
        self.value = value
        self.search_type = search_type
        self.offset = offset
        self.limit = limit
