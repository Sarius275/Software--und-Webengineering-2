"""Populate the local Movie-Matcher database with titles from a line-delimited
JSON file.

Usage (examples)
----------------
Populate the default 1 000 most-popular titles in *movie_ids_06_05_2025.json*:

    python populate_db.py

Specify a custom file and limit:

    python populate_db.py --input-file data/tmdb_ids.json --limit 500

The script will
1. read the source file (one JSON object per line),
2. sort candidates by the *popularity* field (descending),
3. for the top *N* movies fetch full details from TMDB, and
4. store them in the local DB if they are not present yet.

Environment
-----------
Requires a valid TMDB_API_KEY in .env or environment variables so that
`tmdb_interface()` can talk to the API.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List

from loguru import logger

from app import create_app
from app.repositories import db_connector, movie_repo
from app.services.movie import tmdb_interface

# ---------------------------------------------------------------------------
# Default configuration values
# ---------------------------------------------------------------------------

DEFAULT_INPUT_PATH = Path("movie_ids_06_05_2025.json")
DEFAULT_LIMIT = 10_000


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------


def _load_candidates(input_file: Path) -> List[dict[str, Any]]:
    """Read a *JSON Lines* file into memory and return list of dicts."""
    if not input_file.exists():
        logger.error("Input file %s not found", input_file)
        sys.exit(1)

    candidates: list[dict[str, Any]] = []
    with input_file.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                candidates.append(obj)
            except json.JSONDecodeError as exc:
                logger.warning("Skipping malformed JSON line: %s", exc)
                continue
    return candidates


# ---------------------------------------------------------------------------
# Main workflow
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="Populate local DB with TMDB movies")
    parser.add_argument(
        "--input-file",
        type=Path,
        default=DEFAULT_INPUT_PATH,
        help=f"Path to JSONL file (default: {DEFAULT_INPUT_PATH})",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help="Maximum number of movies to import (default: 1000)",
    )
    args = parser.parse_args()

    # ---------------------------------------------------------------------
    # App + DB initialisation (no web-server!)
    # ---------------------------------------------------------------------
    app = create_app()

    connector = db_connector()
    connector.connect()
    connector.create_tables()

    repo = movie_repo()
    tmdb = tmdb_interface()

    with app.app_context():
        candidates = _load_candidates(args.input_file)
        if not candidates:
            logger.warning("No valid movie records found in %s", args.input_file)
            return

        # Sort by popularity (desc)
        candidates.sort(key=lambda d: d.get("popularity", 0), reverse=True)
        selected = candidates[: args.limit]

        logger.info("Importing top %d of %d candidates", len(selected), len(candidates))

        imported = skipped = 0
        for entry in selected:
            movie_id = entry.get("id")
            if movie_id is None:
                skipped += 1
                continue

            if repo.is_movie_in_database(movie_id):
                logger.debug("%d already in DB – skip", movie_id)
                skipped += 1
                continue

            details = tmdb.movie_details(movie_id)
            if details is None:
                logger.warning("TMDB returned no details for %d – skip", movie_id)
                skipped += 1
                continue

            repo.create_movie(details)
            imported += 1
            logger.info(
                f"Imported {details.title} ({movie_id}) [{imported}/{len(selected)}]"
            )

        logger.success(f"Done – {imported} imported, {skipped} skipped")


if __name__ == "__main__":
    main()
