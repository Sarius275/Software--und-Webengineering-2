import time
import uuid
from datetime import datetime, timedelta

from app import create_app
from app.models.user.requests import (
    UserCreateRequestModel,
    UserLoginRequestModel,
    UserChangeProfilePictureRequestModel,
    UserRequestModel,
)
from app.models.voting.requests import VotingCreateRequestModel
from app.repositories import db_connector, user_repo, movie_repo, voting_repo
from app.services.movie import tmdb_interface
from app.utils import setup_logging
from app.utils.enums import ProfilePicture

app = create_app()

# Temporary main method for testing
if __name__ == "__main__":
    logger = setup_logging(app_name="movie-matcher")

    connector = db_connector()
    connector.connect()
    connector.create_tables()

    tmdb_interface = tmdb_interface()
    voting_repository = voting_repo()
    voting_id = uuid.uuid4()
    voting_repository.create_voting(
        request_model=VotingCreateRequestModel(
            voting_id=voting_id,
            start_date=datetime.today().strftime("%Y-%m-%d"),
            end_date=(datetime.today() + timedelta(days=7)).strftime("%Y-%m-%d"),
        )
    )

    voting = voting_repo().voting(voting_id)
    if voting:
        logger.info(
            f"{voting.voting_id} , "
            f"with startdate {voting.start_date} "
            f"and Enddate: {voting.end_date} "
            f"has been created!"
        )
    else:
        logger.info("getting voting failed")

    user_repository = user_repo()

    user_repository.create_user(
        request_model=UserCreateRequestModel(
            username="test", email="test@gmail.com", password="test123"
        )
    )
    login = user_repository.login(
        request_model=UserLoginRequestModel(password="test123", email="test@gmail.com")
    )
    if login:
        logger.info(
            f"User logged in: {login.username}, Profile Picture: {login.profile_picture}"
        )

        # Example: Change profile picture
        result = user_repository.change_profile_picture(
            request_model=UserChangeProfilePictureRequestModel(
                user_id=login.user_id, profile_picture=ProfilePicture.PICTURE_5.value
            )
        )
        logger.info(f"Profile picture change result: {result}")

        # Verify the change
        updated_user = user_repository.user_with_request_model(
            request_model=UserRequestModel(user_id=login.user_id)
        )
        logger.info(f"Updated profile picture: {updated_user.profile_picture}")
    else:
        logger.error("User login failed!")

    # logger.info(random_movie_from_mock_data())
    # request_model = request_model_from_random_json()

    movie_repository = movie_repo()
    popular_movies = movie_repository.popular_movies()

    # if popular_movies:
    #    for movie in popular_movies:
    #        logger.info(f"Currently is {movie.title} a popular movie!")

    # movie_repository.create_movie(request_model=request_model)

    # search_results = movie_repository.search_movies(
    #     request_model=MovieSearchRequestModel(
    #        search_type=SearchType.TITLE, value="Fuck ju"
    #    )
    # )

    # if search_results:
    #    for movie in search_results:
    #        logger.info(movie.title)
    # else:
    #    logger.warning("No movies found or an error occurred during search")
    # logger.info(request_model.title)
    # logger.info(request_model.streaming_availability)

    app.run(host="0.0.0.0", port=8080, debug=False)
    logger.info("Server is running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server will be stopped")
