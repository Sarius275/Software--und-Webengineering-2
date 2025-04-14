import json
import os
import time

import requests

from app.services.tmdb_service import TMDBInterface

tmdb = TMDBInterface()

all_movies = []
total_pages = 300  # 20 Filme pro Seite → 300 Seiten = 6000 Filme

for page in range(1, total_pages + 1):
    print(f"Fetching page {page}")
    url = f"{tmdb.base_url}/movie/popular"
    params = {
        "api_key": tmdb.api_key,
        "language": os.getenv("TMDB_LANGUAGE"),
        "page": page
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()
        for movie in data.get("results", []):
            movie_id = movie["id"]
            details = tmdb.get_movie_details(movie_id)
            streaming = tmdb.get_streaming_availability(movie_id)

            if details:
                providers = []
                if streaming:
                    results = streaming.get("results", {})
                    de_data = results.get("DE", {})
                    providers = [provider.get("provider_name") for provider in de_data.get("flatrate", [])]

                movie_data = {
                    "id": movie_id,
                    "title": details.get("title"),
                    "searches": 0,  # Platzhalter: Anzahl Suchanfragen
                    "description": details.get("overview"),
                    "release_date": details.get("release_date"),
                    "overview": details.get("overview"),
                    "poster_path": f"https://image.tmdb.org/t/p/w500{details.get('poster_path')}" if details.get(
                        "poster_path") else None,
                    "genres": [genre["name"] for genre in details.get("genres", [])],
                    "runtime": details.get("runtime"),
                    "vote_average": details.get("vote_average"),
                    "streaming_availability": providers
                }
                all_movies.append(movie_data)
                time.sleep(0.3)  # Optional: Vermeidet Rate-Limit
            else:
                print(f"Fehler bei Film ID {movie_id}")
    else:
        print("Fehler beim Abrufen der Seite", page)

# In JSON schreiben
with open("mock_movies.json", "w", encoding="utf-8") as f:
    json.dump(all_movies, f, ensure_ascii=False, indent=4)

print(f"{len(all_movies)} Filme gespeichert.")
