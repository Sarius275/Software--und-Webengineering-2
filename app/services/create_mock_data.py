import json
import time

from app.models.movie.requests import MovieRequestModel
from app.services.tmdb_service import TMDBInterface

tmdb = TMDBInterface()
MOVIE_LIMIT_PAGES = 300
SLEEP_TIME = 0.3
OUTPUT_FILE = "mock_movies.json"


def fetch_popular_movies_page(page: int) -> list[MovieRequestModel]:
    """Fetches a single page of popular movies using the TMDBInterface.

    Args:
        page (int): The page number to fetch.

    Returns:
        list: A list of MovieRequestModel objects.
    """
    return tmdb.get_popular_movies(page)


def build_movie_data(movie: MovieRequestModel) -> dict:
    """Builds a single movie's structured data.

    Args:
        movie (dict): The MovieRequestModel object.

    Returns:
        dict: Structured movie info.
    """
    return {
        "id": movie.movie_id,
        "title": movie.title,
        "description": movie.description,
        "release_date": movie.release_date,
        "poster_path": movie.poster_path,
        "genres": movie.genres,
        "runtime": movie.runtime,
        "vote_average": movie.vote_average,
        "streaming_availability": movie.streaming_availability,
    }


def save_movies_to_file(movies: list, filename: str):
    """saves the movie list to a JSON file.

    Args:
        movies (list): List of movie data.
        filename (str): Output file name.
    """
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(movies, f, ensure_ascii=False, indent=4)


def generate_mock_movies():
    """Main function to fetch, process, and save mock movies."""
    all_movies = []

    for page in range(1, MOVIE_LIMIT_PAGES):
        print(f"Fetching page {page}")
        popular_movies = fetch_popular_movies_page(page)

        for movie in popular_movies:
            movie_data = build_movie_data(movie)
            all_movies.append(movie_data)
            time.sleep(SLEEP_TIME)

    save_movies_to_file(all_movies, OUTPUT_FILE)
    print(f"{len(all_movies)} movies saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    generate_mock_movies()
