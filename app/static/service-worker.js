const CACHE_VERSION = "1.0.1";
const STATIC_CACHE = `moviematcher-static-v${CACHE_VERSION}`;
const DYNAMIC_CACHE = `moviematcher-dynamic-v${CACHE_VERSION}`;
const IMAGE_CACHE = `moviematcher-images-v${CACHE_VERSION}`;

const STATIC_ASSETS = [
    "/",
    "/static/style.css",
    "/static/styles/pwa.css",
    "/static/scripts/app.js",
    "/static/scripts/mobile_menu_toggle.js",
    "/static/icons/icon-192x192.png",
    "/static/icons/icon-512x512.png",
    "/static/icons/logo-moviematcher.svg",
    "/offline",
    "/login",
    "/signup",
];

// Assets that should never be cached
const NEVER_CACHE = [
    "/profile/update-password",
    "/profile/update-profile-picture",
    "/logout",
    "/api/",
];

self.addEventListener("install", (event) => {
    console.log("[Service Worker] Installing...");
    event.waitUntil(
        caches
            .open(STATIC_CACHE)
            .then((cache) => {
                console.log("[Service Worker] Caching static assets");
                return cache.addAll(STATIC_ASSETS);
            })
            .then(() => {
                console.log("[Service Worker] Installation complete");
                return self.skipWaiting();
            })
            .catch((error) => {
                console.error("[Service Worker] Installation failed:", error);
            })
    );
});

self.addEventListener("activate", (event) => {
    console.log("[Service Worker] Activating...");
    event.waitUntil(
        caches
            .keys()
            .then((cacheNames) => {
                return Promise.all(
                    cacheNames.map((cacheName) => {
                        // Delete any cache that doesn't match current version
                        if (
                            cacheName !== STATIC_CACHE &&
                            cacheName !== DYNAMIC_CACHE &&
                            cacheName !== IMAGE_CACHE
                        ) {
                            console.log("[Service Worker] Deleting old cache:", cacheName);
                            return caches.delete(cacheName);
                        }
                    })
                );
            })
            .then(() => {
                console.log("[Service Worker] Activation complete");
                return self.clients.claim();
            })
    );
});

self.addEventListener("fetch", (event) => {
    const { request } = event;
    const url = new URL(request.url);

    // Only handle GET requests
    if (request.method !== "GET") {
        return;
    }

    // Skip requests that should never be cached
    if (NEVER_CACHE.some((path) => url.pathname.includes(path))) {
        return;
    }

    // Navigation requests (page loads)
    if (request.mode === "navigate") {
        event.respondWith(
            fetch(request)
                .then((response) => {
                    // Only cache successful responses
                    if (response.status === 200) {
                        const responseClone = response.clone();
                        caches
                            .open(DYNAMIC_CACHE)
                            .then((cache) => cache.put(request, responseClone));
                    }
                    return response;
                })
                .catch(() => {
                    return caches
                        .match(request)
                        .then((response) => response || caches.match("/offline"));
                })
        );
        return;
    }

    // Static assets (CSS, JS, icons) - Cache First
    if (request.url.includes("/static/")) {
        event.respondWith(
            caches.match(request).then((response) => {
                if (response) {
                    return response;
                }
                return fetch(request).then((response) => {
                    if (response.status === 200) {
                        const responseClone = response.clone();
                        caches
                            .open(STATIC_CACHE)
                            .then((cache) => cache.put(request, responseClone));
                    }
                    return response;
                });
            })
        );
        return;
    }

    // External images (TMDB posters) - Cache First with fallback
    if (request.url.includes("image.tmdb.org") || request.url.includes("tmdb.org")) {
        event.respondWith(
            caches.match(request).then((response) => {
                if (response) {
                    return response;
                }
                return fetch(request)
                    .then((response) => {
                        if (response.status === 200) {
                            const responseClone = response.clone();
                            caches
                                .open(IMAGE_CACHE)
                                .then((cache) => cache.put(request, responseClone));
                        }
                        return response;
                    })
                    .catch(() => {
                        // Return placeholder image if network fails
                        return caches.match("/static/images/poster_placeholder.svg");
                    });
            })
        );
        return;
    }

    // Movie rating endpoints - Network First
    if (
        request.url.includes("/movies/") &&
        (request.url.includes("/rate") || request.url.includes("/rating"))
    ) {
        event.respondWith(
            fetch(request).catch(() => {
                return caches.match(request);
            })
        );
        return;
    }

    // Default: Network First, fallback to cache
    event.respondWith(
        fetch(request)
            .then((response) => {
                // Cache successful responses for non-API requests
                if (response.status === 200 && !url.pathname.startsWith("/api/")) {
                    const responseClone = response.clone();
                    caches.open(DYNAMIC_CACHE).then((cache) => cache.put(request, responseClone));
                }
                return response;
            })
            .catch(() => caches.match(request))
    );
});

// Background sync for offline actions
self.addEventListener("sync", (event) => {
    console.log("[Service Worker] Background sync event:", event.tag);

    if (event.tag === "movie-rating-sync") {
        event.waitUntil(syncPendingRatings());
    } else if (event.tag === "background-sync") {
        event.waitUntil(doBackgroundSync());
    }
});

async function syncPendingRatings() {
    console.log("[Service Worker] Syncing pending movie ratings...");
    try {
        // Get pending ratings from IndexedDB or localStorage
        const pendingRatings = JSON.parse(localStorage.getItem("pendingRatings") || "[]");

        for (const rating of pendingRatings) {
            try {
                const response = await fetch(`/movies/${rating.movieId}/rate`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({ rating: rating.rating }),
                });

                if (response.ok) {
                    console.log(
                        `[Service Worker] Successfully synced rating for movie ${rating.movieId}`
                    );
                }
            } catch (error) {
                console.error(
                    `[Service Worker] Failed to sync rating for movie ${rating.movieId}:`,
                    error
                );
            }
        }

        // Clear synced ratings
        localStorage.removeItem("pendingRatings");
    } catch (error) {
        console.error("[Service Worker] Error during rating sync:", error);
    }
}

function doBackgroundSync() {
    console.log("[Service Worker] Background sync triggered");
    return Promise.all([
        syncPendingRatings(),
        // Add other sync operations here
    ]);
}

// Push notification handler
self.addEventListener("push", (event) => {
    console.log("[Service Worker] Push notification received:", event);

    let notificationData;
    try {
        notificationData = event.data ? event.data.json() : {};
    } catch (error) {
        notificationData = {
            message: event.data ? event.data.text() : "New update from MovieMatcher!",
        };
    }

    const options = {
        body: notificationData.message || "Check out new movie recommendations!",
        icon: "/static/icons/icon-192x192.png",
        badge: "/static/icons/icon-72x72.png",
        vibrate: [100, 50, 100],
        data: {
            url: notificationData.url || "/",
            timestamp: Date.now(),
        },
        actions: [
            {
                action: "view",
                title: "View",
                icon: "/static/icons/icon-eye.svg",
            },
            {
                action: "close",
                title: "Close",
            },
        ],
        requireInteraction: false,
        silent: false,
    };

    event.waitUntil(self.registration.showNotification("MovieMatcher", options));
});

// Handle notification clicks
self.addEventListener("notificationclick", (event) => {
    console.log("[Service Worker] Notification clicked:", event);

    event.notification.close();

    if (event.action === "view" || !event.action) {
        const urlToOpen = event.notification.data?.url || "/";

        event.waitUntil(
            clients.matchAll({ type: "window", includeUncontrolled: true }).then((clientList) => {
                // Check if app is already open
                for (const client of clientList) {
                    if (client.url.includes(urlToOpen) && "focus" in client) {
                        return client.focus();
                    }
                }

                // Open new window/tab
                if (clients.openWindow) {
                    return clients.openWindow(urlToOpen);
                }
            })
        );
    }
});
