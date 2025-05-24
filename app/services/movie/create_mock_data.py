import json
import os
import time

from app.models.movie.requests import MovieCreateRequestModel
from app.services.movie import tmdb_interface
from app.services.movie.tmdb_service import default_request

tmdb = tmdb_interface()
TMDB_LANGUAGE = os.getenv("TMDB_LANGUAGE")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
MOVIE_LIMIT_PAGES = 300
MOVIES_PER_PAGE = 20
SLEEP_TIME = 0.3
OUTPUT_FILE = "../mock_movies.json"


def fetch_popular_movies_page(page: int) -> list:
    """Fetches a single page of popular movies from TMDB

    Args:
        page (int): The page number to fetch

    Returns:
        list: A list of movies from the response
    """
    url = f"{tmdb.base_url}/movie/popular"
    params = {
        "api_key": tmdb.api_key,
        "language": TMDB_LANGUAGE,
        "page": page,
    }

    return default_request(url, params).get("results", [])


def streaming_providers(movie_id: int) -> list:
    """Fetches available streaming providers for a movie

    Args:
        movie_id (int): The movie ID

    Returns:
        list: List of provider names
    """
    streaming = tmdb.streaming_availability(movie_id)
    if not streaming:
        return []
    return [p.get("provider_name") for p in streaming]


def build_movie_data(movie_id: int, details: MovieCreateRequestModel) -> dict:
    """Builds a single movie's structured data

    Args:
        movie_id (int): The movie ID
        details (dict): The TMDB movie details

    Returns:
        dict: Structured movie info
    """
    return {
        "id": movie_id,
        "title": details.title,
        "description": details.description or "No description available",
        "release_date": details.release_date,
        "poster_path": details.poster_path,
        "genres": details.genres,
        "runtime": details.runtime,
        "vote_average": details.vote_average,
        "streaming_availability": streaming_providers(movie_id),
    }


def save_movies_to_file(movies: list, filename: str):
    """Saves the movie list to a JSON file

    Args:
        movies (list): List of movie data
        filename (str): Output file name
    """
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(movies, f, ensure_ascii=False, indent=4)


def generate_mock_movies():
    """Main function to fetch, process, and save mock movies"""
    all_movies = []

    for page in range(1, MOVIE_LIMIT_PAGES + 1):
        print(f"Fetching page {page}")
        popular_movies = fetch_popular_movies_page(page)

        for movie in popular_movies:
            movie_id = movie["id"]
            details = tmdb.movie_details(movie_id)
            if not details:
                print(f"Failed to fetch details for movie ID {movie_id}")
                continue

            movie_data = build_movie_data(movie_id, details)
            all_movies.append(movie_data)
            time.sleep(SLEEP_TIME)

    save_movies_to_file(all_movies, OUTPUT_FILE)
    print(f"{len(all_movies)} movies saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    generate_mock_movies()
