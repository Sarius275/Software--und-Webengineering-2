import requests
from typing import Optional, Dict, List
from loguru import logger

from app.models.movie.requests import MovieCreateRequestModel
from app.utils.enums import SearchType
from app.config import settings

# Load configuration from Settings
LANGUAGE = settings.LANGUAGE
REGION = settings.REGION


def default_request(endpoint_url: str, query_params: Dict[str, str]) -> Optional[Dict]:
    """
    Executes a GET request to the specified TMDB endpoint with timeout and exception handling.

    Args:
        endpoint_url (str): Full URL of the TMDB API endpoint.
        query_params (Dict[str, str]): Dictionary of query parameters.

    Returns:
        Optional[Dict]: Parsed JSON response on success, otherwise None.
    """
    try:
        logger.info(f"Requesting {endpoint_url} with parameters: {query_params}")
        http_response = requests.get(endpoint_url, params=query_params, timeout=10)
        http_response.raise_for_status()
        logger.info(f"Successful response from {endpoint_url}")
        return http_response.json()
    except requests.Timeout:
        logger.error(f"Timeout when requesting {endpoint_url}")
    except requests.RequestException as error:
        logger.error(f"Error during request to {endpoint_url}: {error}")
    return None


class TMDBInterface:
    """
    TMDB API v3 interface for fetching movie data, searching, listing popular titles,
    and retrieving regional streaming availability.
    Supports genre ID to name mapping and multi-page pagination.
    """

    def __init__(self):
        self.api_key: str = settings.TMDB_API_KEY
        self.base_url: str = "https://api.themoviedb.org/3"

        if not self.api_key:
            logger.error("TMDB_API_KEY must be configured in Settings.")
            raise ValueError("Missing TMDB API key for TMDBInterface initialization.")

        # Preload genre ID to name mapping
        self.genre_id_to_name: Dict[int, str] = self._load_genre_mapping()
        logger.info("Initialized TMDBInterface with genre mapping loaded.")

    def _load_genre_mapping(self) -> Dict[int, str]:
        """
        Retrieves the list of movie genres from TMDB and constructs a mapping
        from genre ID to genre name.

        Returns:
            Dict[int, str]: Dictionary mapping genre IDs to their names.
        """
        genres_url = f"{self.base_url}/genre/movie/list"
        api_request_parameters = {"api_key": self.api_key, "language": LANGUAGE}
        genre_data = default_request(genres_url, api_request_parameters)
        if not genre_data or "genres" not in genre_data:
            logger.warning("Genre mapping could not be loaded; using empty mapping.")
            return {}
        genre_id_to_name_map = {
            entry.get("id"): entry.get("name") for entry in genre_data.get("genres", [])
        }
        logger.info(f"Loaded {len(genre_id_to_name_map)} genres from TMDB.")
        return genre_id_to_name_map

    def _fetch_movies(
        self,
        api_endpoint: str,
        base_parameters: Dict[str, str],
        total_pages: int = 1,
    ) -> List[MovieCreateRequestModel]:
        """
        Fetches movies from a specified TMDB endpoint with support for multiple pages.

        Args:
            api_endpoint (str): Path of the API endpoint (e.g., "movie/popular").
            base_parameters (Dict[str, str]): Base query parameters (excluding API key, language, page).
            total_pages (int): Number of pages to retrieve.

        Returns:
            List[MovieCreateRequestModel]: Aggregated list of movie models.
        """
        accumulated_movies: List[MovieCreateRequestModel] = []

        for page_index in range(1, total_pages + 1):
            endpoint_url = f"{self.base_url}/{api_endpoint}"
            query_parameters = {
                **base_parameters,
                "api_key": self.api_key,
                "language": LANGUAGE,
                "page": str(page_index),
            }
            logger.info(f"Fetching page {page_index} for endpoint '{api_endpoint}'")
            page_data = default_request(endpoint_url, query_parameters)

            if not page_data or "results" not in page_data:
                logger.warning(f"No results on page {page_index} for '{api_endpoint}'")
                break

            for movie_item in page_data["results"]:
                try:
                    # Convert genre IDs to names
                    raw_genre_ids = movie_item.get("genre_ids", [])
                    genre_names = [
                        self.genre_id_to_name.get(gid, "Unknown")
                        for gid in raw_genre_ids
                    ]

                    movie_model = MovieCreateRequestModel(
                        movie_id=movie_item.get("id"),
                        title=movie_item.get("title", ""),
                        description=movie_item.get(
                            "overview", "No description available"
                        ),
                        release_date=movie_item.get("release_date", "0000-00-00"),
                        runtime=movie_item.get("runtime", 0),
                        poster_path=movie_item.get("poster_path", ""),
                        genres=genre_names,
                        vote_average=movie_item.get("vote_average", 0.0),
                        streaming_availability=self.streaming_availability(
                            movie_item.get("id")
                        ),
                    )
                    accumulated_movies.append(movie_model)
                except Exception as error:
                    logger.error(f"Error processing movie item: {movie_item}: {error}")

        logger.info(
            f"Retrieved {len(accumulated_movies)} total movies from '{api_endpoint}' across {total_pages} pages"
        )
        return accumulated_movies

    def movie_by_id(self, movie_id: int) -> Optional[MovieCreateRequestModel]:
        """
        Retrieves detailed information for a single movie by its TMDB ID.
        """
        logger.info(f"Fetching movie details for ID: {movie_id}")
        detail_url = f"{self.base_url}/movie/{movie_id}"
        detail_params = {"api_key": self.api_key, "language": LANGUAGE}
        detail_data = default_request(detail_url, detail_params)

        if not detail_data:
            logger.warning(f"No details returned for movie ID {movie_id}")
            return None

        try:
            raw_genre_ids = detail_data.get("genre_ids", [])
            genre_names = [
                self.genre_id_to_name.get(gid, "Unknown") for gid in raw_genre_ids
            ]
            return MovieCreateRequestModel(
                movie_id=detail_data.get("id"),
                title=detail_data.get("title", ""),
                description=detail_data.get("overview", "No description available"),
                release_date=detail_data.get("release_date", "0000-00-00"),
                runtime=detail_data.get("runtime", 0),
                poster_path=detail_data.get("poster_path", ""),
                genres=genre_names,
                vote_average=detail_data.get("vote_average", 0.0),
                streaming_availability=self.streaming_availability(movie_id),
            )
        except Exception as error:
            logger.error(
                f"Failed to build MovieCreateRequestModel for ID {movie_id}: {error}"
            )
            return None

    def search_movies(
        self,
        search_type: SearchType,
        query_value: str,
        total_pages: int = 1,
    ) -> List[MovieCreateRequestModel]:
        """
        Searches for movies by title or genre and supports pagination.

        Args:
            search_type (SearchType): Enum specifying search by TITLE or GENRE.
            query_value (str): Search term or genre value.
            total_pages (int): Number of pages to retrieve.

        Returns:
            List[MovieCreateRequestModel]
        """
        logger.info(
            f"Searching movies by {search_type.name}='{query_value}' over {total_pages} pages"
        )
        endpoint_path = (
            "discover/movie" if search_type == SearchType.GENRE else "search/movie"
        )
        base_query_params = {str(search_type.value): query_value}
        return self._fetch_movies(endpoint_path, base_query_params, total_pages)

    def popular_movies(
        self,
        total_pages: int = 1,
    ) -> List[MovieCreateRequestModel]:
        """
        Retrieves the most popular movies, aggregated over multiple pages.

        Args:
            total_pages (int): Number of result pages to fetch.

        Returns:
            List[MovieCreateRequestModel]
        """
        logger.info(f"Fetching popular movies over {total_pages} pages")
        return self._fetch_movies("movie/popular", {}, total_pages)

    def streaming_availability(self, movie_id: int) -> List[dict]:
        """
        Retrieves flatrate streaming providers for a movie within the configured region.
        Returns a deduplicated list of provider dictionaries containing:
          - provider_id (int)
          - provider_name (str)
          - logo_path (str)
        """
        availability_url = f"{self.base_url}/movie/{movie_id}/watch/providers"
        availability_params = {
            "api_key": self.api_key,
            "language": LANGUAGE,
            "watch_region": REGION,
        }
        provider_data = default_request(availability_url, availability_params)
        if (
            not provider_data
            or "results" not in provider_data
            or REGION not in provider_data["results"]
        ):
            logger.warning(f"No providers for movie {movie_id} in region {REGION}")
            return []

        region_providers = provider_data["results"][REGION].get("flatrate", [])
        unique_providers: List[dict] = []
        observed_ids = set()

        for provider_entry in region_providers:
            provider_id = provider_entry.get("provider_id")
            if provider_id and provider_id not in observed_ids:
                observed_ids.add(provider_id)
                unique_providers.append(
                    {
                        "provider_id": provider_id,
                        "provider_name": provider_entry.get("provider_name", ""),
                        "logo_path": provider_entry.get("logo_path", ""),
                    }
                )

        logger.info(
            f"Identified {len(unique_providers)} unique providers for movie {movie_id} in {REGION}"
        )
        return unique_providers
