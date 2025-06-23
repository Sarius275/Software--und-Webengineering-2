document.addEventListener("DOMContentLoaded", () => {
    console.log("MovieMatcher PWA loaded");

    if (window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone) {
        console.log("Running in standalone mode");
        document.body.classList.add("standalone");
    }

    updateNetworkStatus();
    setupInstallListeners();
    setupOfflineSupport();

    window.addEventListener("online", updateNetworkStatus);
    window.addEventListener("offline", updateNetworkStatus);

    setInterval(updateNetworkStatus, 30000);
});

function updateNetworkStatus() {
    const isOnline = navigator.onLine;
    const wasOffline = localStorage.getItem("wasOffline") === "true";

    if (!isOnline && !wasOffline) {
        showNotification("You are offline. Some features may not be available.", "warning");
        localStorage.setItem("wasOffline", "true");
        document.body.classList.add("offline");
    } else if (isOnline && wasOffline) {
        showNotification("You are back online!", "success");
        localStorage.setItem("wasOffline", "false");
        document.body.classList.remove("offline");

        if ("serviceWorker" in navigator && "SyncManager" in window) {
            navigator.serviceWorker.ready
                .then((registration) => {
                    return registration.sync.register("background-sync");
                })
                .catch((error) => {
                    console.log("Background sync registration failed:", error);
                });
        }
    }
}

function setupInstallListeners() {
    let deferredPrompt;

    window.addEventListener("beforeinstallprompt", (e) => {
        console.log("Install prompt triggered");
        e.preventDefault();
        deferredPrompt = e;

        const lastDismissed = localStorage.getItem("installPromptDismissed");
        const daysSinceDismiss = lastDismissed
            ? (Date.now() - parseInt(lastDismissed)) / (1000 * 60 * 60 * 24)
            : 999;

        if (daysSinceDismiss > 7) {
            showInstallPrompt();
        }
    });

    function showInstallPrompt() {
        const installPrompt = document.createElement("div");
        installPrompt.className = "install-prompt app-notification app-notification--install";
        installPrompt.innerHTML = `
            <div class="install-prompt__content">
                <span>Install MovieMatcher for a better experience!</span>
                <div class="install-prompt__buttons">
                    <button class="install-btn">Install</button>
                    <button class="dismiss-btn">Not Now</button>
                </div>
            </div>
        `;

        document.body.appendChild(installPrompt);
        setTimeout(() => installPrompt.classList.add("show"), 100);

        installPrompt.querySelector(".install-btn").addEventListener("click", async () => {
            if (deferredPrompt) {
                deferredPrompt.prompt();
                const { outcome } = await deferredPrompt.userChoice;
                console.log("Install prompt result:", outcome);
                deferredPrompt = null;
                hideInstallPrompt(installPrompt);
            }
        });

        installPrompt.querySelector(".dismiss-btn").addEventListener("click", () => {
            localStorage.setItem("installPromptDismissed", Date.now().toString());
            hideInstallPrompt(installPrompt);
        });

        setTimeout(() => {
            if (document.body.contains(installPrompt)) {
                hideInstallPrompt(installPrompt);
            }
        }, 10000);
    }

    function hideInstallPrompt(prompt) {
        prompt.classList.remove("show");
        setTimeout(() => {
            if (document.body.contains(prompt)) {
                document.body.removeChild(prompt);
            }
        }, 300);
    }

    window.addEventListener("appinstalled", () => {
        console.log("PWA was installed");
        showNotification("MovieMatcher has been installed successfully!", "success");

        if (typeof gtag !== "undefined") {
            gtag("event", "app_installed", {
                event_category: "PWA",
                event_label: "MovieMatcher",
            });
        }
    });
}

function setupOfflineSupport() {
    if (typeof window.submitOfflineRating === "undefined") {
        window.submitOfflineRating = function (movieId, rating) {
            const pendingRatings = JSON.parse(localStorage.getItem("pendingRatings") || "[]");

            const existingIndex = pendingRatings.findIndex((r) => r.movieId === movieId);

            if (existingIndex >= 0) {
                pendingRatings[existingIndex].rating = rating;
                pendingRatings[existingIndex].timestamp = Date.now();
            } else {
                pendingRatings.push({
                    movieId,
                    rating,
                    timestamp: Date.now(),
                });
            }

            localStorage.setItem("pendingRatings", JSON.stringify(pendingRatings));
            showNotification("Rating saved offline. Will sync when back online.", "info");

            if ("serviceWorker" in navigator && "SyncManager" in window) {
                navigator.serviceWorker.ready
                    .then((registration) => {
                        return registration.sync.register("movie-rating-sync");
                    })
                    .catch((error) => {
                        console.log("Background sync registration failed:", error);
                    });
            }
        };
    }
}

function addToFavorites(movieId) {
    if (!navigator.onLine) {
        showNotification("You're offline. Please try again when connected.", "warning");
        return;
    }

    fetch("/api/favorites/add", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ movie_id: movieId }),
    })
        .then((response) => {
            if (!response.ok) {
                throw new Error("Network response was not ok");
            }
            return response.json();
        })
        .then((data) => {
            showNotification("Movie added to favorites!", "success");
        })
        .catch((error) => {
            console.error("Error adding to favorites:", error);
            showNotification("Failed to add to favorites. Please try again.", "error");
        });
}

function searchMoviesOffline(query) {
    console.log("Performing offline search for:", query);
    const cachedResults = localStorage.getItem(`search_${query.toLowerCase()}`);
    return cachedResults ? JSON.parse(cachedResults) : [];
}

function checkPWAFeatures() {
    const features = {
        serviceWorker: "serviceWorker" in navigator,
        pushNotifications: "PushManager" in window,
        backgroundSync: "SyncManager" in window,
        badging: "setAppBadge" in navigator,
        webShare: "share" in navigator,
    };

    console.log("PWA Features Available:", features);
    return features;
}
