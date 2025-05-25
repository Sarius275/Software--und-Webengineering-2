"""
PWA-specific routes for the MovieMatcher application.

This module defines routes that are necessary for the Progressive Web App functionality,
including service worker, manifest, and offline page handling.
"""

from flask import Blueprint, send_from_directory, render_template, jsonify, Response
from loguru import logger
from datetime import datetime, UTC

bp = Blueprint("pwa_routes", __name__)


@bp.route("/service-worker.js")
def service_worker() -> Response:
    """
    Serve the service worker JavaScript file.

    Returns:
        Response: Service worker JavaScript file with appropriate mimetype.
    """
    logger.debug("Serving service-worker.js")
    return send_from_directory(
        "static", "service-worker.js", mimetype="application/javascript"
    )


@bp.route("/manifest.json")
def manifest() -> Response:
    """
    Serve the web app manifest JSON file.

    Returns:
        Response: Manifest JSON file with appropriate mimetype.
    """
    logger.debug("Serving manifest.json")
    return send_from_directory(
        "static", "manifest.json", mimetype="application/manifest+json"
    )


@bp.route("/offline")
def offline() -> str:
    """
    Render the offline page for when the user has no internet connection.

    Returns:
        Response: Rendered offline.html template.
    """
    logger.debug("Rendering offline page")
    return render_template("offline.html")


@bp.route("/api/connection-test")
def connection_test() -> dict[str, str]:
    """
    Simple endpoint to test if the API is reachable.
    Used by the PWA to check connectivity.

    Returns:
        Response: JSON with status and timestamp.
    """
    logger.debug("API connection test")

    return jsonify({"status": "online", "timestamp": datetime.now(UTC).isoformat()})
