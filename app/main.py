import time
from datetime import datetime, timedelta

from app import create_app
from app.models.group.requests import (
    GroupCreateRequestModel,
    GroupAddMovieSuggestionRequestModel,
)
from app.models.movie.requests import MovieRequestModel
from app.models.user.requests import (
    UserCreateRequestModel,
    UserLoginRequestModel,
    UserChangeProfilePictureRequestModel,
    UserRequestModel,
)
from app.repositories import (
    db_connector,
    user_repo,
    group_repo,
    voting_repo,
    movie_repo,
)
from app.models.voting.requests import (
    VotingCreateRequestModel,
    NominateMovieRequestModel,
    VoteForMovieRequestModel,
    AllUsersVotedForAllMoviesRequestModel,
    AllUsersNominatedMovieRequestModel,
)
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

    user_repository = user_repo()
    movie_repository = movie_repo()
    movie_repository.init_genres()

    user_repository.create_user(
        request_model=UserCreateRequestModel(
            username="Luigi", email="luigi@gmail.com", password="luigi123"
        )
    )
    user_repository.create_user(
        request_model=UserCreateRequestModel(
            username="Mario", email="mario@gmail.com", password="mario123"
        )
    )

    login = user_repository.login(
        request_model=UserLoginRequestModel(
            password="mario123", email="mario@gmail.com"
        )
    )

    login2 = user_repository.login(
        request_model=UserLoginRequestModel(
            password="luigi123", email="luigi@gmail.com"
        )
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
    movie_request_model = MovieRequestModel(movie_id=315635)

    movie_repository = movie_repo()
    # response = movie_repository.search_movie_by_id(request_model=MovieRequestModel(movie_id=315635))
    # if response:
    #    logger.info(f"The movie {response.title} has the following streaming provider")
    #    for provider in response.streaming_availability:
    #        logger.info(f"- {provider.provider_name} ({provider.provider_id})")
    #        movie_repository.popular_movies()

    movie_repository.create_movie(request_model=movie_request_model)

    # search_results = movie_repository.search_movies(
    #    request_model=MovieSearchRequestModel(
    #        search_type=SearchType.GENRE, value="Animation", offset=27, limit=36
    #    )
    # )

    # if search_results:
    #    for movie in search_results:
    #        logger.info(movie.title)

    group_repository = group_repo()
    # group_repository.remove_movie_suggestion(request_model=GroupRemoveMovieSuggestionRequestModel(
    #    user_id="f2ee05b6-e769-4d90-884f-ae7ba12a2539",
    #    group_id="776549fc-df24-48f2-bb63-7b0635a73b26",
    #    movie_id=233063
    # ))

    # group_suggestions = group_repository.movie_suggestions_for_group_by_user(request_model=GroupMovieSuggestionsByUserRequestModel(
    #    group_id="776549fc-df24-48f2-bb63-7b0635a73b26",
    #    user_id="f2ee05b6-e769-4590-884f-ae7ba12a2539"
    # ))

    # if group_suggestions:
    #    logger.info(f"Das sind die vorgeschlagenen Filme in der Gruppe von dem Nutzer:")
    #    for suggestion in group_suggestions:
    #        logger.info(f"- {suggestion.movie_response_model.title}")

    # if add_movie_suggestion:
    #    print(f"Der hinzugefügte Film hat den Titel {add_movie_suggestion.movie_response_model.title}")

    # group_repository.member_leave(request_model=GroupMemberLeaveRequestModel(group_id="51732a7d-0a74-4c1d-8644-13f6be577a7f", user_id="f2ee05b6-e769-4d90-884f-ae7ba12a2539"))

    group_create_response = group_repository.create(
        request_model=GroupCreateRequestModel(
            user_id=login.user_id, title="Meine coole Gruppe"
        )
    )

    if group_create_response:
        logger.info(
            f"The user {group_create_response.creator.username} has created the group {group_create_response.title}"
        )
        logger.info(f"group_id: {group_create_response.group_id}")

    add_movie_suggestion = group_repository.add_movie_suggestion(
        request_model=GroupAddMovieSuggestionRequestModel(
            user_id=login.user_id,
            group_id=group_create_response.group_id,
            movie_id=233063,
        )
    )

    add_movie_suggestion2 = group_repository.add_movie_suggestion(
        request_model=GroupAddMovieSuggestionRequestModel(
            user_id=login.user_id,
            group_id=group_create_response.group_id,
            movie_id=315635,
        )
    )

    add_movie_suggestion3 = group_repository.add_movie_suggestion(
        request_model=GroupAddMovieSuggestionRequestModel(
            user_id=login.user_id,
            group_id=group_create_response.group_id,
            movie_id=233062,
        )
    )

    add_movie_suggestion4 = group_repository.add_movie_suggestion(
        request_model=GroupAddMovieSuggestionRequestModel(
            user_id=login.user_id,
            group_id=group_create_response.group_id,
            movie_id=233061,
        )
    )

    if (
        add_movie_suggestion
        and add_movie_suggestion2
        and add_movie_suggestion3
        and add_movie_suggestion4
    ):
        logger.info(
            f"User {login.username} has added the movies to the group {group_create_response.title}"
        )

    # groups = group_repository.groups_by_user(
    #    GroupsByUserRequestModel(user_id="ff9258d7-7ae8-4ad8-acff-325cedacacbb")
    # )
    # if groups:
    #    for group in groups:
    #       logger.info(f"Der Nutzer ist in der Gruppe {group.title}")

    # group_repository.add_member(
    #    request_model=GroupAddMemberRequestModel(group_id="51732a7d-0a74-4c1d-8644-13f6be577a7f",
    #                                             user_id="ff9258d7-7ae8-4ad8-acff-325cedacacbb"))

    # is_changed = group_repository.change_title(request_model=GroupChangeTitleRequestModel(group_id="4ab8cc4f-b88d-440c-aaa1-d07b502a505d", title="Rainer Winkler Filmbande", user_id="f2ee05b6-e769-4d90-884f-ae7ba12a2539"))

    voting_repository = voting_repo()

    voting_create_response = voting_repository.create_voting(
        request_model=VotingCreateRequestModel(
            group_id=group_create_response.group_id,
            start_date=datetime.today(),
            end_date=(datetime.today() + timedelta(days=7)),
        )
    )

    if voting_create_response:
        logger.info(
            f"voting({voting_create_response.voting_id}) was created for group "
            f"Group ({group_create_response.group_id})"
            f"startdate {voting_create_response.start_date} "
            f"and enddate: {voting_create_response.end_date} !"
        )
    else:
        logger.info("getting voting failed")

    voting_nominated_movie = voting_repository.nominate_movie(
        request_model=NominateMovieRequestModel(
            voting_id=voting_create_response.voting_id,
            user_id=login.user_id,
            movie_id=group_repository.movie_suggestions_by_group(
                group_create_response.group_id
            )[0].movie_response_model.movie_id,
        )
    )

    voting_nominated_movie2 = voting_repository.nominate_movie(
        request_model=NominateMovieRequestModel(
            voting_id=voting_create_response.voting_id,
            user_id=login2.user_id,
            movie_id=group_repository.movie_suggestions_by_group(
                group_create_response.group_id
            )[1].movie_response_model.movie_id,
        )
    )

    if voting_nominated_movie and voting_nominated_movie2:
        logger.info(
            f"User {voting_nominated_movie.username} has nominated the movie {voting_nominated_movie.movie_id} "
            f"for the voting {voting_nominated_movie.voting_id}!"
            f"User {voting_nominated_movie2.username} has nominated the movie {voting_nominated_movie2.movie_id} "
            f"for the voting {voting_nominated_movie2.voting_id}!"
        )

    if voting_repository.all_users_nominated_movie(
        request_model=AllUsersNominatedMovieRequestModel(
            group_id=group_create_response.group_id
        )
    ):
        logger.info(
            "All users have nominated for all movies in the group! Continuing with voting..."
        )
        mario_vote_for_movie1 = voting_repository.vote_for_movie(
            request_model=VoteForMovieRequestModel(
                voting_id=voting_create_response.voting_id,
                user_id=login.user_id,
                movie_id=group_repository.movie_suggestions_by_group(
                    group_create_response.group_id
                )[0].movie_response_model.movie_id,
                vote=2,
            )
        )

        mario_vote_for_movie2 = voting_repository.vote_for_movie(
            request_model=VoteForMovieRequestModel(
                voting_id=voting_create_response.voting_id,
                user_id=login.user_id,
                movie_id=group_repository.movie_suggestions_by_group(
                    group_create_response.group_id
                )[1].movie_response_model.movie_id,
                vote=1,
            )
        )

        luigi_vote_for_movie1 = voting_repository.vote_for_movie(
            request_model=VoteForMovieRequestModel(
                voting_id=voting_create_response.voting_id,
                user_id=login2.user_id,
                movie_id=group_repository.movie_suggestions_by_group(
                    group_create_response.group_id
                )[0].movie_response_model.movie_id,
                vote=2,
            )
        )
        luigi_vote_for_movie2 = voting_repository.vote_for_movie(
            request_model=VoteForMovieRequestModel(
                voting_id=voting_create_response.voting_id,
                user_id=login2.user_id,
                movie_id=group_repository.movie_suggestions_by_group(
                    group_create_response.group_id
                )[1].movie_response_model.movie_id,
                vote=1,
            )
        )

        if (
            mario_vote_for_movie1
            and mario_vote_for_movie2
            and luigi_vote_for_movie1
            and luigi_vote_for_movie2
        ):
            logger.info(
                f"User {mario_vote_for_movie1.user_id} has voted for the movie {mario_vote_for_movie1.movie_id} "
                f"with a rating of {mario_vote_for_movie1.vote} in the voting {mario_vote_for_movie1.voting_id}!"
                f"User {mario_vote_for_movie2.user_id} has voted for the movie {mario_vote_for_movie2.movie_id} "
                f"with a rating of {mario_vote_for_movie2.vote} in the voting {mario_vote_for_movie2.voting_id}!"
                f"User {luigi_vote_for_movie1.user_id} has voted for the movie {luigi_vote_for_movie1.movie_id} "
                f"with a rating of {luigi_vote_for_movie1.vote} in the voting {luigi_vote_for_movie1.voting_id}!"
            )

        if voting_repository.all_users_voted_for_all_movies(
            AllUsersVotedForAllMoviesRequestModel(
                group_id=group_create_response.group_id
            )
        ):
            logger.info(
                "All users have voted for all movies! Continuing with voting..."
            )
            voting_repository.determine_winning_movie(
                request_model=UserRequestModel(user_id=login.user_id)
            )
            logger.info(
                f"Winning movie has been determined! {voting_repository.winning_movie.title} ({voting_repository.winning_movie.id})"
            )
        else:
            logger.info(
                "Not all users have voted for all movies in the group. Something went wrong!"
            )

    else:
        logger.info(
            "Not all users have voted for all movies in the group. Somthing went wrong!"
        )

    app.run(host="0.0.0.0", port=8080, debug=False)
    logger.info("Server is running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server will be stopped")
