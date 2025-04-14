import os
import requests
from dotenv import load_dotenv

# Lade Umgebungsvariablen aus der .env-Datei
load_dotenv()
LANGUAGE = os.getenv('TMDB_LANGUAGE')

class TMDBInterface:
    def __init__(self):
        # Holen des API-Schlüssels aus den Umgebungsvariablen
        self.api_key = os.getenv("TMDB_KEY")
        self.base_url = "https://api.themoviedb.org/3"

    def search_movie(self, query):
        """Sucht nach einem Film anhand eines Suchbegriffs"""
        url = f"{self.base_url}/search/movie"
        params = {
            "api_key": self.api_key,
            "query": query,
            "language": LANGUAGE,
        }
        response = requests.get(url, params=params)
        if response.status_code == 200:
            return response.json()
        else:
            print("Error:", response.status_code)
            return None

    def get_movie_details(self, movie_id):
        """Liefert Details zu einem bestimmten Film basierend auf der movie_id"""
        url = f"{self.base_url}/movie/{movie_id}"
        params = {
            "api_key": self.api_key,
            "language": LANGUAGE
        }
        response = requests.get(url, params=params)
        if response.status_code == 200:
            return response.json()
        else:
            print("Error:", response.status_code)
            return None

    def get_streaming_availability(self, movie_id):
        """Liefert Informationen zur Streaming-Verfügbarkeit eines Films"""
        url = f"{self.base_url}/movie/{movie_id}/watch/providers"
        params = {
            "api_key": self.api_key
        }
        response = requests.get(url, params=params)
        if response.status_code == 200:
            return response.json()
        else:
            print("Error:", response.status_code)
            return None

    def get_movie_cover(self, movie_id):
        """Gibt die URL des Filmcovers zurück"""
        movie_details = self.get_movie_details(movie_id)
        if movie_details:
            poster_path = movie_details.get("poster_path", "")
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
        return None

    def get_movie_genre(self, movie_id):
        """Gibt eine Liste von Genres für einen Film zurück"""
        movie_details = self.get_movie_details(movie_id)
        if movie_details:
            return [genre["name"] for genre in movie_details.get("genres", [])]
        return []

