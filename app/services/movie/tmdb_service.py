import threading
from typing import Optional, Dict, List, Any, Callable
from loguru import logger
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

from app.models.genre.requests import GenreRequestModel
from app.models.movie.requests import MovieCreateRequestModel
from app.models.streaming_services.requests.streaming_provider_request_model import (
    StreamingProviderRequestModel,
)
from app.utils.enums import SearchType
from app.config import settings

# Load configuration from Settings
LANGUAGE = settings.TMDB_LANGUAGE
REGION = settings.TMDB_REGION
TMDB_URL = settings.TMDB_URL

# Internal tuneables
_MAX_PARALLEL_REQUESTS = 4  # respect TMDB ~4 req/s guideline
_tls = threading.local()


def _build_session() -> requests.Session:
    """Create a tuned ``requests.Session`` pre-mounted with a reusable pool."""
    session = requests.Session()

    retry_cfg = Retry(
        total=2, backoff_factor=0.3, status_forcelist=(500, 502, 503, 504)
    )
    adapter = HTTPAdapter(pool_connections=20, pool_maxsize=40, max_retries=retry_cfg)
    session.mount("https://", adapter)

    session.headers.update(
        {
            "Accept-Encoding": "gzip, br",
            "User-Agent": "movie-matcher/1.0 (+https://github.com/team18)",
        }
    )
    return session


def _get_session() -> requests.Session:
    """Return a thread-local session instance."""
    if not hasattr(_tls, "session"):
        _tls.session = _build_session()
    return _tls.session


def default_request(
    endpoint_url: str,
    query_params: Dict[str, str],
) -> Optional[Dict]:
    """
    Executes a GET request to the specified TMDB endpoint with timeout and exception handling.

    Args:
        endpoint_url (str): Full URL of the TMDB API endpoint.
        query_params (Dict[str, str]): Dictionary of query parameters.

    Returns:
        Optional[Dict]: Parsed JSON response on success, otherwise None.
    """
    try:
        logger.info(
            f"Requesting {endpoint_url} with parameters: { {k: v for k, v in query_params.items() if k != 'api_key'} }"
        )
        session = _get_session()
        try:
            http_response = session.get(endpoint_url, params=query_params, timeout=5)
        except requests.RequestException:
            # Session rebuild on failure
            logger.debug("Re-creating HTTP session after connection error")
            session.close()

            # Defensive: discard and rebuild a broken session for this thread
            _tls.session = _build_session()
            session = _tls.session

            http_response = session.get(endpoint_url, params=query_params, timeout=5)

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
        self.base_url: str = TMDB_URL

        if not self.api_key:
            logger.error("TMDB_API_KEY must be configured in Settings.")
            raise ValueError("Missing TMDB API key for TMDBInterface initialization.")

        # Preload genre ID to name mapping
        self.genre_id_to_name: Dict[int, str] = self._load_genre_mapping()
        logger.info("Initialized TMDBInterface with genre mapping loaded.")

        # In-memory caches to reduce redundant API calls (cleared on process restart)
        # Key: movie_id, Value: cached result
        self._availability_cache: Dict[int, List[StreamingProviderRequestModel]] = {}
        self._details_cache: Dict[int, Optional[MovieCreateRequestModel]] = {}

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
        Retrieve movies from a TMDB endpoint across multiple pages.

        Args:
            api_endpoint (str): Relative path of TMDB API endpoint (e.g., "movie/popular").
            base_parameters (Dict[str, str]): Query parameters excluding API key, language, and page.
            total_pages (int): Number of pages to retrieve.

        Returns:
            List[MovieCreateRequestModel]: Combined list of movie creation requests.
        """
        # Fetch pages concurrently up to TMDB's 4-requests-per-second guideline.
        if total_pages == 1:
            return self._fetch_movies_from_single_page(api_endpoint, base_parameters, 1)

        max_workers = min(_MAX_PARALLEL_REQUESTS, total_pages)
        all_movies: List[MovieCreateRequestModel] = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(
                    self._fetch_movies_from_single_page,
                    api_endpoint,
                    base_parameters,
                    page_number,
                )
                for page_number in range(1, total_pages + 1)
            ]
            for fut in as_completed(futures):
                try:
                    page_movies = fut.result() or []
                    all_movies.extend(page_movies)
                except Exception as exc:
                    logger.error(f"Error fetching movie page asynchronously: {exc}")

        logger.info(
            f"Retrieved {len(all_movies)} total movies from '{api_endpoint}' across {total_pages} pages"
        )
        return all_movies

    def _fetch_movies_from_single_page(
        self,
        api_endpoint: str,
        base_parameters: Dict[str, str],
        page_number: int,
    ) -> List[MovieCreateRequestModel]:
        """
        Fetches a single page of movies and processes each entry into a model.

        Args:
            api_endpoint (str): Relative path of TMDB API endpoint.
            base_parameters (Dict[str, str]): Query parameters excluding API key, language, and page.
            page_number (int): Page index to retrieve.

        Returns:
            List[MovieCreateRequestModel]: List of processed movie models for the page.
        """
        endpoint_url = f"{self.base_url}/{api_endpoint}"
        query_parameters = {
            **base_parameters,
            "api_key": self.api_key,
            "language": LANGUAGE,
            "page": str(page_number),
        }

        logger.info(f"Fetching page {page_number} for endpoint '{api_endpoint}'")
        response_data = default_request(endpoint_url, query_parameters)

        if not response_data or "results" not in response_data:
            return []

        movie_items = response_data["results"]

        movie_ids = [item.get("id") for item in movie_items if item.get("id")]
        provider_map = self._parallel_map(self.streaming_availability, movie_ids)
        return self._convert_movie_items(movie_items, provider_map)

    def _parallel_map(
        self,
        fn: Callable[[int], List[StreamingProviderRequestModel]],
        movie_ids: List[int],
    ) -> Dict[int, List[StreamingProviderRequestModel]]:
        """Run *fn* over *movie_ids* concurrently and return a mapping of results."""
        result: Dict[int, List[StreamingProviderRequestModel]] = {}
        if not movie_ids:
            return result

        with ThreadPoolExecutor(
            max_workers=min(_MAX_PARALLEL_REQUESTS, len(movie_ids))
        ) as pool:
            future_map = {pool.submit(fn, m_id): m_id for m_id in movie_ids}
            for fut in as_completed(future_map):
                m_id = future_map[fut]
                try:
                    result[m_id] = fut.result()
                except Exception as exc:
                    logger.error(f"provider fetch failed for {m_id}: {exc}")
                    result[m_id] = []
        return result

    def _convert_movie_items(
        self,
        raw_movie_items: List[Dict[str, Any]],
        provider_map: Optional[Dict[int, List[StreamingProviderRequestModel]]] = None,
    ) -> List[MovieCreateRequestModel]:
        """
        Converts a list of raw TMDB movie items into request models.

        Args:
            raw_movie_items (List[Dict[str, Any]]): Raw movie items from TMDB.
            provider_map (Optional[Dict[int, List[StreamingProviderRequestModel]]]): Map of movie IDs to their provider lists.

        Returns:
            List[MovieCreateRequestModel]: Processed movie models.
        """
        processed_movies: List[MovieCreateRequestModel] = []

        for item in raw_movie_items:
            try:
                movie_model = MovieCreateRequestModel(
                    movie_id=item.get("id"),
                    title=item.get("title", ""),
                    description=item.get("overview", "No description available"),
                    release_date=item.get("release_date", "0000-00-00"),
                    runtime=item.get("runtime", 0),
                    poster_path=item.get("poster_path", ""),
                    genres=[
                        GenreRequestModel(
                            genre_id=genre_id,
                            name=self.genre_id_to_name.get(genre_id, "Unknown"),
                        )
                        for genre_id in item.get("genre_ids", [])
                    ],
                    vote_average=item.get("vote_average", 0.0),
                    streaming_availability=(
                        provider_map.get(item.get("id"), []) if provider_map else []
                    ),
                )
                processed_movies.append(movie_model)
            except Exception as processing_error:
                logger.error(
                    f"Error processing movie item {item.get('id')}: {processing_error}"
                )

        return processed_movies

    def movie_details(self, movie_id: int) -> Optional[MovieCreateRequestModel]:
        """Return detailed information for a movie (cached)."""
        if movie_id in self._details_cache:
            return self._details_cache[movie_id]

        logger.info(f"Fetching movie details for ID: {movie_id}")
        detail_url = f"{self.base_url}/movie/{movie_id}"
        detail_params = {
            "api_key": self.api_key,
            "language": LANGUAGE,
            # pull providers in same request to avoid extra round-trip
            "append_to_response": "watch/providers",
            "watch_region": REGION,
        }
        detail_data = default_request(detail_url, detail_params)

        if not detail_data:
            logger.warning(f"No details returned for movie ID {movie_id}")
            self._details_cache[movie_id] = None
            return None

        try:
            model = MovieCreateRequestModel(
                movie_id=detail_data.get("id"),
                title=detail_data.get("title", ""),
                description=detail_data.get("overview", "No description available"),
                release_date=detail_data.get("release_date", "0000-00-00"),
                runtime=detail_data.get("runtime", 0),
                poster_path=detail_data.get("poster_path", ""),
                genres=[
                    GenreRequestModel(genre_id=genre.get("id"), name=genre.get("name"))
                    for genre in detail_data.get("genres", [])
                ],
                vote_average=detail_data.get("vote_average", 0.0),
                streaming_availability=self._extract_providers(detail_data),
            )

            self._details_cache[movie_id] = model
            if len(self._details_cache) > 1024:
                self._details_cache.pop(next(iter(self._details_cache)))
            return model

        except Exception as error:
            logger.error(
                f"Failed to build MovieCreateRequestModel for ID {movie_id}: {error}"
            )
            return None

    def _extract_providers(
        self, detail_data: Dict[str, Any]
    ) -> List[StreamingProviderRequestModel]:
        """Helper to extract regional flatrate providers from a detail endpoint response."""
        providers_section = (
            detail_data.get("watch/providers", {})
            .get("results", {})
            .get(REGION, {})
            .get("flatrate", [])
        )
        providers: list[StreamingProviderRequestModel] = []
        for entry in providers_section:
            providers.append(
                StreamingProviderRequestModel(
                    provider_id=entry.get("provider_id"),
                    provider_name=entry.get("provider_name"),
                    logo_path=entry.get("logo_path"),
                    display_priority=entry.get("display_priority"),
                )
            )
        return providers

    def search_movies(
        self,
        search_type: SearchType,
        query_value: str | int,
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

    def streaming_availability(
        self, movie_id: int
    ) -> List[StreamingProviderRequestModel]:
        """Return flatrate streaming providers for a movie within the configured region.

        Results are cached in-memory for the lifetime of the process to avoid
        repeated API calls when the same movie is processed multiple times
        (e.g., list view followed by detail view).
        """

        if movie_id in self._availability_cache:
            return self._availability_cache[movie_id]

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
            self._availability_cache[movie_id] = []
            return []

        region_providers = provider_data["results"][REGION].get("flatrate", [])
        unique_providers: List[StreamingProviderRequestModel] = []

        for provider_entry in region_providers:
            unique_providers.append(
                StreamingProviderRequestModel(
                    provider_id=provider_entry.get("provider_id"),
                    provider_name=provider_entry.get("provider_name"),
                    logo_path=provider_entry.get("logo_path"),
                    display_priority=provider_entry.get("display_priority"),
                )
            )
        logger.info(
            f"Identified {len(unique_providers)} unique providers for movie {movie_id} in {REGION}"
        )

        self._availability_cache[movie_id] = unique_providers
        if len(self._availability_cache) > 4096:
            self._availability_cache.pop(next(iter(self._availability_cache)))
        return unique_providers
