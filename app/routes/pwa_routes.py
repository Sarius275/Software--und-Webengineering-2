from flask import (
    Blueprint,
    send_from_directory,
    render_template,
    jsonify,
    Response,
    abort,
)
from loguru import logger
from datetime import datetime, UTC
from app.config import settings

bp = Blueprint("pwa_routes", __name__)


@bp.route("/service-worker.js")
def service_worker() -> Response:
    """
    Serve the service worker JavaScript file.

    Returns:
        Response: Service worker JavaScript file with appropriate mimetype.
    """
    if settings.DEV_MODE:
        logger.debug(
            "PWA is disabled in development mode. Aborting service worker request."
        )
        abort(404)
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
    if settings.DEV_MODE:
        logger.debug("PWA is disabled in development mode. Aborting manifest request.")
        abort(404)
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
    return render_template("offline.html")


@bp.route("/api/connection-test")
def connection_test() -> dict[str, str]:
    """
    Simple endpoint to test if the API is reachable.
    Used by the PWA to check connectivity.

    Returns:
        Response: JSON with status and timestamp.
    """
    return jsonify({"status": "online", "timestamp": datetime.now(UTC).isoformat()})
