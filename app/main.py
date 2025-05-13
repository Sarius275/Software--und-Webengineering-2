import time

from app import create_app
from app.models.movie.requests import MovieSearchRequestModel
from app.repositories import DatabaseConnector
from app.repositories.database_connection import default_connection
from app.repositories.movie_repository import MovieRepository
from app.repositories.user_repository import UserRepository
from app.services.movie import TMDBInterface
from app.utils import setup_logging
from app.utils.enums import SearchType

app = create_app()

# Temporary main method for testing
if __name__ == "__main__":
    logger = setup_logging(app_name="movie-matcher")
    tmdb_interface = TMDBInterface()
    connector = DatabaseConnector(connection=default_connection())
    connector.connect()
    connector.create_tables()

    user_repository = UserRepository(database=connector)
    # user_repository.create_user(
    #    request_model=UserCreateRequestModel(
    #         username="test", email="test@gmail.com", password="test123"
    #    )
    # )
    # login = user_repository.login(request_model=UserLoginRequestModel(
    #     password="test123", email="test@gmail.com"
    # ))
    # if login:
    #    logger.info(login.username)
    # else:
    #    logger.error("User login failed!")

    # logger.info(random_movie_from_mock_data())
    # request_model = request_model_from_random_json()

    movie_repository = MovieRepository(database=connector, movie_api=tmdb_interface)
    # movie_repository.create_movie(request_model=request_model)

    search_results = movie_repository.search_movies(
        request_model=MovieSearchRequestModel(
            search_type=SearchType.TITLE, value="Fuck ju"
        )
    )

    if search_results:
        for movie in search_results:
            logger.info(movie.title)
    else:
        logger.warning("No movies found or an error occurred during search")
    # logger.info(request_model.title)
    # logger.info(request_model.streaming_availability)

    app.run(host="0.0.0.0", port=8080, debug=False)
    logger.info("Server is running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server will be stopped")
