from app.models.movie.responses.movie_recommendation_response_model import (
    MovieRecommendationResponseModel,
)
from app.repository.database_connection import default_connection
from app.repository.movie_repository import MovieRepository
from app.repository import DatabaseConnector
from loguru import logger


class MovieRecommendationService:
    def __init__(self):
        """
        Initializes the recommendation service with a database connection
        and repository.
        """
        try:
            connection = default_connection()
            self.database = DatabaseConnector(connection)
            self.database.connect()
            self.movie_repository = MovieRepository(self.database)
            logger.info("MovieRecommendationService initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize MovieRecommendationService: {e}")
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
        except Exception as e:
            logger.error(f"Error while fetching recommendations: {e}")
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
            movies = self.movie_repository.get_movies_by_genres(genre_ids)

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
        except Exception as e:
            logger.error(f"Error while fetching movies by genres: {e}")
            return None

    def _popular_movies(self) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches random movies from the database.

        Returns:
            list[MovieResponseModel]: A list of random movies.
        """
        try:
            logger.info("Fetching random movies from the database.")
            movies = self.movie_repository.get_popular_movies()
            logger.info(f"Successfully fetched {len(movies)} random movies.")
            return movies
        except Exception as e:
            logger.error(f"Error while fetching random movies: {e}")
            return None
