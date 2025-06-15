from typing import Optional, List
from loguru import logger

from app.models.movie.responses import MovieRecommendationResponseModel
from app.models import User
from app.repositories import movie_repo, movie_rating_repo


class MovieRecommendationService:
    """Service for generating movie recommendations"""

    _instance = None

    def __new__(cls, movie_repository=None, rating_repository=None):
        """
        Singleton pattern implementation for MovieRecommendationService

        Args:
            movie_repository: Optional repository for testing
            rating_repository: Optional repository for testing
        """
        if (
            cls._instance is None
            or movie_repository is not None
            or rating_repository is not None
        ):
            instance = super(MovieRecommendationService, cls).__new__(cls)
            instance._initialize(movie_repository, rating_repository)

            # Only set as singleton if not for testing
            if movie_repository is None and rating_repository is None:
                cls._instance = instance
            return instance
        return cls._instance

    def _initialize(self, movie_repository=None, rating_repository=None):
        """
        Initializes the recommendation service

        Args:
            movie_repository: Optional repository for testing
            rating_repository: Optional repository for testing
        """
        try:
            self.movie_repository = (
                movie_repository if movie_repository is not None else movie_repo()
            )
            self.movie_rating_repository = (
                rating_repository
                if rating_repository is not None
                else movie_rating_repo()
            )
            logger.info("MovieRecommendationService initialized successfully.")
        except Exception as exception:
            logger.error(
                f"Failed to initialize MovieRecommendationService: {exception}"
            )
            raise

    def recommendations(
        self, user: Optional[User] = None
    ) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches movie recommendations based on the user's preferences and ratings.
        If no user is provided, fetch popular movies.

        Args:
            user (User): The user object (optional).

        Returns:
            list[MovieRecommendationResponseModel]: A list of recommended movies.
        """
        try:
            # If we have a user with ratings, use those to personalize recommendations
            if user and self.movie_rating_repository:
                logger.info(
                    f"Fetching personalized recommendations for user: {user.user_id}"
                )
                user_ratings = self.movie_rating_repository.user_ratings(user.user_id)

                if user_ratings:
                    logger.info(
                        f"Found {len(user_ratings)} ratings for user {user.user_id}"
                    )
                    return self._personalized_recommendations(user, user_ratings)

            # Default to popular movies
            logger.info("Fetching popular movie recommendations.")
            return self._popular_movies()
        except Exception as exception:
            logger.error(f"Error while fetching recommendations: {exception}")
            return None

    def _personalized_recommendations(
        self, user: "User", user_ratings: List
    ) -> list[MovieRecommendationResponseModel] | None:
        """
        Creates personalized recommendations based on user's past ratings

        Args:
            user (User): The user to get recommendations for
            user_ratings (List): The user's past ratings

        Returns:
            list[MovieRecommendationResponseModel]: Personalized movie recommendations
        """
        try:
            logger.info(
                f"Generating personalized recommendations for user {user.user_id}"
            )

            # Extract movies the user liked and disliked
            liked_movies = [
                rating.movie_id for rating in user_ratings if rating.rating is True
            ]
            disliked_movies = [
                rating.movie_id for rating in user_ratings if rating.rating is False
            ]

            if not liked_movies:
                logger.info(
                    f"User {user.user_id} has no liked movies, defaulting to popular movies"
                )
                # Get popular movies but exclude disliked ones
                popular = self._popular_movies()
                if popular and disliked_movies:
                    # Korrektur: movie.movie_id statt movie.id
                    return [
                        movie
                        for movie in popular
                        if movie.movie_id not in disliked_movies
                    ]
                return popular

            # Sammle alle bewerteten Filme, indem wir für jeden Film-ID die _movie Methode aufrufen
            all_rated_movies = []
            for movie_id in liked_movies:
                movie = self.movie_repository._movie(movie_id)
                if movie:
                    all_rated_movies.append(movie)

            recommended_movies = []
            for movie in all_rated_movies:
                similar_movies = self.movie_repository.similar_movies(movie.id)
                if similar_movies:
                    recommended_movies.extend(similar_movies)

            # Remove duplicates
            unique_recommended = []
            seen_ids = set()
            for movie in recommended_movies:
                # Korrektur: movie.movie_id statt movie.id
                if movie.movie_id not in seen_ids:
                    unique_recommended.append(movie)
                    seen_ids.add(movie.movie_id)

            # Remove disliked movies from recommendations
            if disliked_movies:
                filtered_recommendations = [
                    # Korrektur: movie.movie_id statt movie.id
                    movie
                    for movie in unique_recommended
                    if movie.movie_id not in disliked_movies
                ]
                logger.info(
                    f"Removed {len(unique_recommended) - len(filtered_recommendations)} disliked movies from recommendations"
                )
                unique_recommended = filtered_recommendations

            # Calculate scores for the recommended movies based on likes
            return self._score_by_likes_dislikes(
                unique_recommended, liked_movies, disliked_movies
            )

        except Exception as exception:
            logger.error(f"Error generating personalized recommendations: {exception}")
            return None

    def _popular_movies(self) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches popular movies from the database.

        Returns:
            list[MovieRecommendationResponseModel]: A list of popular movies.
        """
        try:
            logger.info("Fetching popular movies from the database.")
            movies = self.movie_repository.popular_movies()
            logger.info(f"Successfully fetched {len(movies)} popular movies.")
            return movies
        except Exception as exception:
            logger.error(f"Error while fetching popular movies: {exception}")
            return None

    def _score_by_likes_dislikes(
        self,
        movies: list[MovieRecommendationResponseModel],
        liked_movie_ids: list[int],
        disliked_movie_ids: list[int],
    ) -> list[MovieRecommendationResponseModel]:
        """
        Scores and ranks movies based on user's likes and dislikes.

        Args:
            movies: List of movies to score
            liked_movie_ids: IDs of movies liked by the user
            disliked_movie_ids: IDs of movies disliked by the user

        Returns:
            list[MovieRecommendationResponseModel]: A ranked list of movies
        """
        try:
            logger.info(
                f"Scoring {len(movies)} movies based on {len(liked_movie_ids)} likes and {len(disliked_movie_ids)} dislikes"
            )

            liked_movies = []
            for movie_id in liked_movie_ids:
                movie = self.movie_repository._movie(movie_id)
                if movie:
                    liked_movies.append(movie)

            def ensure_movie_recommendation_model(
                movie,
            ) -> MovieRecommendationResponseModel:
                """
                Ensures that the provided object is a MovieRecommendationResponseModel.
                If it's a Movie object, it will be converted to a MovieRecommendationResponseModel.

                Args:
                    movie: A Movie or MovieRecommendationResponseModel object

                Returns:
                    MovieRecommendationResponseModel: The original object or a converted version
                """
                if hasattr(movie, "id") and not hasattr(movie, "movie_id"):
                    # This is a Movie object that needs to be converted
                    return MovieRecommendationResponseModel(
                        movie_id=movie.id,
                        title=movie.title,
                        genres=[genre.id for genre in movie.genres]
                        if hasattr(movie, "genres") and movie.genres
                        else [],
                        vote_average=movie.vote_average,
                    )
                return movie  # It's already a MovieRecommendationResponseModel

            def calculate_similarity(
                movie1: MovieRecommendationResponseModel,
                movie2: MovieRecommendationResponseModel,
            ) -> float:
                """
                Calculate similarity score between two movies based on genres and other factors.
                Args:
                    movie1: MovieRecommendationResponseModel object for the first movie
                    movie2: MovieRecommendationResponseModel object for the second movie

                Returns:
                    float: Similarity score between the two movies
                """
                score = 0.0
                if (
                    hasattr(movie1, "genres")
                    and hasattr(movie2, "genres")
                    and movie1.genres
                    and movie2.genres
                ):
                    # If we have genre information, use it for similarity score
                    movie1_genres = set(movie1.genres)
                    movie2_genres = set(movie2.genres)
                    genre_overlap = len(movie1_genres.intersection(movie2_genres))
                    score += genre_overlap * 0.5  # Weight for genre overlap

                if hasattr(movie1, "vote_average") and hasattr(movie2, "vote_average"):
                    vote_diff = abs(movie1.vote_average - movie2.vote_average)
                    score += max(0.0, 1.0 - (vote_diff / 10.0))

                return score

            # For each movie to score, calculate its similarity to each liked movie
            movie_scores = {}
            for movie in movies:
                if (
                    movie.movie_id in liked_movie_ids
                    or movie.movie_id in disliked_movie_ids
                ):
                    continue

                movie_response = ensure_movie_recommendation_model(movie)
                total_similarity = 0.0

                for liked_movie in liked_movies:
                    liked_movie_response = ensure_movie_recommendation_model(
                        liked_movie
                    )
                    similarity = calculate_similarity(
                        movie_response, liked_movie_response
                    )
                    total_similarity += similarity

                if hasattr(movie, "vote_average"):
                    movie_scores[movie.movie_id] = (
                        movie.vote_average * 0.4 + total_similarity * 0.6
                    )
                else:
                    movie_scores[movie.movie_id] = total_similarity

            sorted_movies = sorted(
                [movie for movie in movies if movie.movie_id in movie_scores],
                key=lambda movie: movie_scores[movie.movie_id],
                reverse=True,
            )

            logger.info(f"Successfully scored and ranked {len(sorted_movies)} movies")
            return sorted_movies

        except Exception as exception:
            logger.error(f"Error while scoring movies: {exception}")
            # Return original movies as fallback
            return movies
