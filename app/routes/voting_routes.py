from typing import List

from flask import Blueprint, render_template, request, jsonify
from flasgger import swag_from
from flask_jwt_extended import jwt_required, get_jwt_identity


from app.repositories import voting_repo, movie_repo
from app.models.voting.requests import (
    VotingUserMovieRequestModel,
    VoteUserMovieRequestModel,
    NominateMovieRequestModel,
    UserHasNominatedRequestModel,
    UserVotesInVotingRequestModel,
    IsMovieAlreadyInVotingRequestModel,
    EndEarlyMovieRequestModel,
)
from app.models.movie.requests import MovieRequestModel
from loguru import logger

bp = Blueprint("voting_routes", __name__, url_prefix="/votings")


@bp.route("/<string:voting_id>", methods=["GET"])
@jwt_required()
@swag_from(
    {
        "tags": ["Votings"],
        "summary": "Show details for a specific voting (movies, progress)",
        "parameters": [
            {
                "name": "voting_id",
                "in": "path",
                "schema": {"type": "string"},
                "required": True,
                "description": "ID of the voting session",
            }
        ],
        "responses": {
            200: {"description": "Voting detail page"},
            404: {"description": "Voting not found"},
        },
    }
)
def voting_detail(voting_id: str):
    """
    Displays the details of a specific voting session, including nominated movies and voting progress.

    Args:
        voting_id (str): The ID of the voting session.

    Returns:
        Response: A rendered HTML page with voting details, nominated movies, and user information.
                  Returns a 404 error if the voting session is not found.
    """
    repository = voting_repo()
    voting_obj = repository._voting(voting_id=voting_id)
    if not voting_obj:
        logger.error(f"Voting session {voting_id} not found")
        return render_template("errors/404.html"), 404

    m_repo = movie_repo()
    movies = []
    for movie in voting_obj.nominated_movies:
        movie_obj = m_repo.search_movie_by_id(MovieRequestModel(movie_id=movie.id))
        if movie_obj is None:
            logger.warning(
                f"Movie with ID {movie.id} not found in the database, using fallback data."
            )
            movie_obj = MovieFallback(movie)
        movies.append(movie_obj)

    current_user_id = get_jwt_identity()

    existing_votes_map = repository.user_votes_in_voting(
        UserVotesInVotingRequestModel(voting_id=voting_id, user_id=current_user_id)
    )

    user_has_voted = existing_votes_map is not None and len(existing_votes_map) > 0

    return render_template(
        "voting_detail.html",
        voting=voting_obj,
        movies=movies,
        user_has_voted=user_has_voted,
        existing_votes=existing_votes_map or {},
    )


@bp.route("/<string:voting_id>/vote", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Votings"],
        "summary": "Submit votes for a voting session",
        "responses": {
            200: {"description": "Votes submitted successfully"},
            400: {"description": "Validation error"},
        },
    }
)
def submit_votes(voting_id: str):
    """
    Submit votes for a voting session.

    Args:
        voting_id (str): The ID of the voting session.

    Returns:
        Response: A JSON response indicating success or failure of the vote submission.
                  Returns a 404 error if the voting session is not found.
                  Returns a 400 error for validation issues.
    """
    repository = voting_repo()
    voting_obj = repository._voting(voting_id=voting_id)

    if not voting_obj:
        logger.error(f"Voting session {voting_id} not found")
        return jsonify({"error": "Voting session not found"}), 404

    current_user_id = get_jwt_identity()

    if not request.is_json:
        logger.error("JSON request body required")
        return jsonify({"error": "JSON request body required"}), 400

    data = request.get_json()
    if not data or "votes" not in data:
        logger.error("Missing 'votes' in request body")
        return jsonify({"error": "Missing 'votes' in request body"}), 400

    votes_data = data["votes"]

    logger.info(f"JSON data received: {votes_data}")

    votes: List[VoteUserMovieRequestModel] = []
    submitted_values = []

    for movie in voting_obj.nominated_movies:
        movie_id_str = str(movie.id)

        if movie_id_str not in votes_data:
            logger.error(
                f"Missing vote for movie {getattr(movie, 'title', 'Unknown')} (ID: {movie.id})"
            )
            return (
                jsonify(
                    {
                        "error": f"Missing vote for movie: {getattr(movie, 'title', 'Unknown')} (ID: {movie.id})"
                    }
                ),
                400,
            )

        try:
            vote_val = int(votes_data[movie_id_str])
            if vote_val < 1 or vote_val > len(voting_obj.nominated_movies):
                logger.error(
                    f"Invalid vote value for movie {getattr(movie, 'title', 'Unknown')}: {vote_val}"
                )
                return (
                    jsonify(
                        {
                            "error": f"Vote value must be between 1 and {len(voting_obj.nominated_movies)}"
                        }
                    ),
                    400,
                )
            submitted_values.append(vote_val)
        except (TypeError, ValueError):
            logger.error(
                f"Invalid vote value for movie {getattr(movie, 'title', 'Unknown')}: {votes_data[movie_id_str]}"
            )
            return (
                jsonify(
                    {
                        "error": f"Invalid vote value submitted for movie {getattr(movie, 'title', 'Unknown')}: {votes_data[movie_id_str]}"
                    }
                ),
                400,
            )

        votes.append(
            VoteUserMovieRequestModel(
                voting_id=voting_id,
                user_id=current_user_id,
                movie_id=movie.id,
                vote=vote_val,
            )
        )

    if len(set(submitted_values)) != len(submitted_values):
        logger.error(
            f"User {current_user_id} submitted duplicate point values for voting {voting_id}: {submitted_values}"
        )
        return jsonify({"error": "Each movie must have a different point value"}), 400

    success = repository.add_user_voting(VotingUserMovieRequestModel(votings=votes))

    if not success:
        logger.error(
            f"Failed to submit votes for voting {voting_id} by user {current_user_id}"
        )
        return jsonify({"error": "Failed to submit votes"}), 400

    logger.info(
        f"User {current_user_id} successfully submitted votes for voting {voting_id}: {votes_data}"
    )
    return jsonify({"message": "Votes submitted successfully"}), 200


@bp.route("/nominate-movie", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Votings"],
        "summary": "Nominate a movie for a voting session",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {
                    "type": "object",
                    "required": ["voting_id", "movie_id"],
                    "properties": {
                        "voting_id": {
                            "type": "string",
                            "description": "ID of the voting session",
                        },
                        "movie_id": {
                            "type": "integer",
                            "description": "ID of the movie to nominate",
                        },
                    },
                },
                "description": "Nomination data",
            }
        ],
        "responses": {
            200: {"description": "Movie nominated successfully"},
            400: {"description": "Validation error or user already nominated"},
            404: {"description": "Voting session not found"},
        },
    }
)
def nominate_movie():
    """
    Nominate a movie for a voting session.

    Returns:
        Response: A JSON response indicating success or failure of the nomination.
                  Returns a 404 error if the voting session is not found.
                  Returns a 400 error for validation issues or if the user has already nominated.
    """
    if not request.is_json:
        logger.error("Nomination request body is not JSON")
        return jsonify({"error": "JSON request body required"}), 400

    data = request.get_json()
    if not data or "voting_id" not in data or "movie_id" not in data:
        logger.error(
            "Nomination request missing 'voting_id' or 'movie_id' in request body"
        )
        return (
            jsonify({"error": "Missing 'voting_id' or 'movie_id' in request body"}),
            400,
        )

    try:
        voting_id = data["voting_id"]
        movie_id = int(data["movie_id"])
        current_user_id = get_jwt_identity()
    except (ValueError, TypeError):
        logger.error(
            f"Invalid parameters: voting_id={data.get('voting_id')}, movie_id={data.get('movie_id')}"
        )
        return jsonify({"error": "Invalid parameter format"}), 400

    repository = voting_repo()

    voting_obj = repository._voting(voting_id=voting_id)
    if not voting_obj:
        logger.error(f"Voting session {voting_id} not found")
        return jsonify({"error": "Voting session not found"}), 404

    if repository.user_has_nominated_for_voting(
        UserHasNominatedRequestModel(voting_id=voting_id, user_id=current_user_id)
    ):
        logger.warning(
            f"User {current_user_id} attempted to nominate a movie for voting {voting_id}, but has already nominated."
        )
        return (
            jsonify(
                {"error": "You have already nominated a movie for this voting session"}
            ),
            400,
        )
    if repository.is_movie_already_in_voting(
        IsMovieAlreadyInVotingRequestModel(voting_id=voting_id, movie_id=movie_id)
    ):
        logger.warning(
            f"User {current_user_id} attempted to nominate movie {movie_id} for voting {voting_id}, but it is already nominated."
        )
        return (
            jsonify(
                {
                    "error": "This movie has already been nominated in this voting session"
                }
            ),
            400,
        )

    success = repository.nominate_movie(
        NominateMovieRequestModel(
            voting_id=voting_id,
            user_id=current_user_id,
            movie_id=movie_id,
        )
    )

    if not success:
        logger.warning(
            f"Failed to nominate movie {movie_id} for voting {voting_id} by user {current_user_id}"
        )
        return jsonify({"error": "Failed to nominate movie"}), 400

    return jsonify({"message": "Movie nominated successfully"}), 200


@bp.route("/<string:voting_id>/check-movie/<int:movie_id>", methods=["GET"])
@jwt_required()
@swag_from(
    {
        "tags": ["Votings"],
        "summary": "Check if a movie is already nominated in a voting session",
        "parameters": [
            {
                "name": "voting_id",
                "in": "path",
                "schema": {"type": "string"},
                "required": True,
                "description": "ID of the voting session",
            },
            {
                "name": "movie_id",
                "in": "path",
                "schema": {"type": "integer"},
                "required": True,
                "description": "ID of the movie to check",
            },
        ],
        "responses": {
            200: {"description": "Check result returned successfully"},
            404: {"description": "Voting session not found"},
        },
    }
)
def check_movie_in_voting(voting_id: str, movie_id: int):
    """
    Check if a movie is already nominated in a voting session.

    Args:
        voting_id (str): The ID of the voting session.
        movie_id (int): The ID of the movie to check.

    Returns:
        Response: A JSON response with the nomination status and user eligibility to nominate.
                  Returns a 404 error if the voting session is not found.
    """
    repository = voting_repo()
    current_user_id = get_jwt_identity()

    voting_obj = repository._voting(voting_id=voting_id)
    if not voting_obj:
        logger.warning(f"Voting session {voting_id} not found")
        return jsonify({"error": "Voting session not found"}), 404

    is_already_nominated = repository.is_movie_already_in_voting(
        IsMovieAlreadyInVotingRequestModel(voting_id=voting_id, movie_id=movie_id)
    )

    user_already_nominated = repository.user_has_nominated_for_voting(
        UserHasNominatedRequestModel(voting_id=voting_id, user_id=current_user_id)
    )

    return (
        jsonify(
            {
                "movie_already_nominated": is_already_nominated,
                "user_already_nominated": user_already_nominated,
                "can_nominate": not is_already_nominated and not user_already_nominated,
                "message": (
                    "This movie has already been nominated"
                    if is_already_nominated
                    else (
                        "You have already nominated a movie for this voting"
                        if user_already_nominated
                        else "Movie can be nominated"
                    )
                ),
            }
        ),
        200,
    )


@bp.route("/<string:voting_id>/end", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Votings"],
        "summary": "End a voting session early",
        "parameters": [
            {
                "name": "voting_id",
                "in": "path",
                "schema": {"type": "string"},
                "required": True,
                "description": "ID of the voting session to end",
            }
        ],
        "responses": {
            200: {"description": "Voting ended successfully"},
            400: {
                "description": "Cannot end voting - no votes cast or other validation error"
            },
            403: {"description": "Only group creator can end voting"},
            404: {"description": "Voting session not found"},
        },
    }
)
def end_voting_early(voting_id: str):
    """
    End a voting session early (only group creator can do this).

    Args:
        voting_id (str): The ID of the voting session to end.

    Returns:
        Response: A JSON response indicating success or failure of ending the voting session.
                  Returns a 404 error if the voting session is not found.
                  Returns a 403 error if the user is not the group creator.
                  Returns a 400 error if no votes have been cast yet.
    """
    repository = voting_repo()
    current_user_id = get_jwt_identity()

    voting_obj = repository._voting(voting_id=voting_id)

    if not voting_obj:
        return jsonify({"error": "Voting session not found"}), 404

    if voting_obj.group.creator_id != current_user_id:
        return jsonify({"error": "Only the group creator can end voting early"}), 403

    success = repository.end_voting_early(
        EndEarlyMovieRequestModel(voting_id=voting_id)
    )

    if not success:
        logger.warning(
            f"User {current_user_id} attempted to end voting {voting_id} early, but no votes were cast."
        )
        return (
            jsonify({"error": "Cannot end voting - no votes have been cast yet"}),
            400,
        )

    logger.info(f"User {current_user_id} ended voting {voting_id} early")

    return jsonify({"message": "Voting ended successfully"}), 200


class MovieFallback:
    def __init__(self, orm_movie):
        self.id = orm_movie.id
        self.movie_id = orm_movie.id
        self.title = orm_movie.title
        self.description = getattr(
            orm_movie, "description", "No description available."
        )
        self.poster_path = getattr(orm_movie, "poster_path", None)
        self.vote_average = getattr(orm_movie, "vote_average", 0.0)
        self.release_date = getattr(orm_movie, "release_date", None)
        self.genres = getattr(orm_movie, "genres", [])
