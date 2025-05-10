from app.models.movie.responses import MovieRecommendationResponseModel
from typing import TYPE_CHECKING
from loguru import logger

if TYPE_CHECKING:
    from app.repositories.movie_repository import MovieRepository


class MovieRecommendationService:
    _instance = None

    def __new__(cls, movie_repository: "MovieRepository"):
        if cls._instance is None:
            cls._instance = super(MovieRecommendationService, cls).__new__(cls)
            cls._instance._initialize(movie_repository)
        return cls._instance

    def _initialize(self, movie_repository: "MovieRepository"):
        """
        Initializes the recommendation service with the provided repositories.
        """
        try:
            self.movie_repository = movie_repository
            logger.info("MovieRecommendationService initialized successfully.")
        except Exception as exception:
            logger.error(
                f"Failed to initialize MovieRecommendationService: {exception}"
            )
            raise

    def recommendations(
        self, user=None
    ) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches movie recommendations based on the user's preferences.
        If no user is provided, fetch random movies.

        Args:
            user (User): The user object (optional).

        Returns:
            list[MovieResponseModel]: A list of recommended movies.
        """
        try:
            if user and getattr(user, "genre_preferences", None):
                logger.info(
                    f"Fetching recommendations for user with genre preferences: {user.genre_preferences}"
                )
                return self._by_genres(user.genre_preferences)
            logger.info("Fetching random movie recommendations.")
            return self._popular_movies()
        except Exception as exception:
            logger.error(f"Error while fetching recommendations: {exception}")
            return None

    def _by_genres(
        self, genre_ids: list[int]
    ) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches and ranks movies based on genre preferences and additional criteria.

        Args:
            genre_ids (list): List of genre IDs.

        Returns:
            list[MovieResponseModel]: A list of ranked movies matching the genre preferences.
        """
        try:
            logger.info(f"Fetching movies by genres: {genre_ids}")
            movies = self.movie_repository.mock_movies_by_genres(genre_ids)

            def calculate_score(movie: MovieRecommendationResponseModel) -> float:
                """Add a scoring mechanism based on genre match and vote_average

                Args:
                    movie (MovieResponseModel): The movie object.

                Returns:
                    float: The calculated score for the movie.
                """
                genre_match_count = len(set(genre_ids) & set(movie.genres))
                return (
                    genre_match_count * 2 + movie.vote_average
                )  # Weight genre matches 2 times higher

            ranked_movies = sorted(movies, key=calculate_score, reverse=True)
            logger.info(f"Successfully ranked {len(ranked_movies)} movies by genres.")
            return ranked_movies
        except Exception as exception:
            logger.error(f"Error while fetching movies by genres: {exception}")
            return None

    def _popular_movies(self) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches random movies from the database.

        Returns:
            list[MovieResponseModel]: A list of random movies.
        """
        try:
            logger.info("Fetching random movies from the database.")
            movies = self.movie_repository.mock_popular_movies()
            logger.info(f"Successfully fetched {len(movies)} random movies.")
            return movies
        except Exception as exception:
            logger.error(f"Error while fetching random movies: {exception}")
            return None
