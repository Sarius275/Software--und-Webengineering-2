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
    Serve the service worker JavaScript file with proper headers.

    Returns PWA service worker only in production mode.
    In development mode, returns a no-op service worker.

    Returns:
        Response: Service worker JavaScript file with appropriate mimetype.
    """
    if settings.DEV_MODE:
        # Return a no-op service worker in development mode
        logger.debug("Serving no-op service worker for development mode")
        no_op_worker = """
// No-op service worker for development mode
console.log('[Service Worker] Development mode - PWA features disabled');

self.addEventListener('install', event => {
    console.log('[Service Worker] No-op install');
    self.skipWaiting();
});

self.addEventListener('activate', event => {
    console.log('[Service Worker] No-op activate');
    event.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', event => {
    // Do nothing - let all requests pass through normally
});
""".strip()

        response = Response(no_op_worker, mimetype="application/javascript")
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

    try:
        logger.debug("Serving service-worker.js")
        response = send_from_directory(
            "static", "service-worker.js", mimetype="application/javascript"
        )
        # Set proper caching headers for production
        response.headers["Cache-Control"] = "no-cache"
        response.headers["Service-Worker-Allowed"] = "/"
        return response
    except FileNotFoundError:
        logger.error("Service worker file not found")
        abort(404)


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

    try:
        logger.debug("Serving manifest.json")
        response = send_from_directory(
            "static", "manifest.json", mimetype="application/manifest+json"
        )
        # Set proper caching headers
        response.headers["Cache-Control"] = "public, max-age=86400"  # 1 day
        return response
    except FileNotFoundError:
        logger.error("Manifest file not found")
        abort(404)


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
