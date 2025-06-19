document.addEventListener("DOMContentLoaded", function () {
    const voteButtons = document.querySelectorAll(".button--vote");

    // Fetch current ratings for all movies on the page only when authenticated
    if (typeof window.USER_IS_AUTHENTICATED === "boolean" && window.USER_IS_AUTHENTICATED) {
        fetchCurrentRatings();
    }

    voteButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            if (this.hasAttribute("disabled")) {
                console.log("Button is disabled. User might need to log in.");
                return;
            }

            // Try to find movie ID from movie card first, then from movie detail page
            const movieCard = this.closest(".movie-card");
            let movieId = null;

            if (movieCard) {
                movieId = movieCard.getAttribute("data-movie-id");
            } else {
                // Check if we're on a movie detail page
                const movieDetailPage = document.querySelector("[data-movie-id]");
                if (movieDetailPage) {
                    movieId = movieDetailPage.getAttribute("data-movie-id");
                }
            }

            const action = this.getAttribute("data-action");

            if (!movieId) {
                console.error("Movie ID not found on movie card or page");
                return;
            }

            // The rating value: true for like, false for dislike
            const rating = action === "like";

            // If button is already active, we're toggling it off
            const wasActive = this.classList.contains("button--active");

            // Deactivate all vote buttons in this context (card or page)
            const container = movieCard || document;
            const allVoteButtons = container.querySelectorAll(".button--vote");
            allVoteButtons.forEach(function (btn) {
                btn.classList.remove("button--active");
            });

            // If the button wasn't active before, activate it
            // (If it was active, we leave it deactivated - toggling the rating off)
            if (!wasActive) {
                this.classList.add("button--active");
                submitRating(movieId, rating);
            } else {
                // This would be a "remove rating" feature, which isn't in the current API
                // For now, we'll just log it
                console.log(`Rating removed for movie ${movieId}`);
            }
        });
    });

    /**
     * Submit a rating (like/dislike) for a movie to the backend
     *
     * @param {number} movieId - The ID of the movie
     * @param {boolean} rating - true for like, false for dislike
     */
    function submitRating(movieId, rating) {
        // Check if offline and handle accordingly
        if (!navigator.onLine) {
            if (typeof window.submitOfflineRating === "function") {
                window.submitOfflineRating(movieId, rating);
                return;
            } else {
                console.error("Offline rating handler not available");
                if (typeof window.showNotification === "function") {
                    window.showNotification(
                        "You're offline. Please try again when connected.",
                        "warning"
                    );
                } else {
                    alert("You're offline. Please try again when connected.");
                }
                return;
            }
        }

        fetch(`/movies/${movieId}/rate`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ rating: rating }),
            credentials: "same-origin",
        })
            .then((response) => {
                if (!response.ok) {
                    if (response.status === 401) {
                        // User isn't logged in, redirect to login page
                        window.location.href = "/login";
                        return;
                    }
                    throw new Error(`HTTP error! Status: ${response.status}`);
                }
                return response.json();
            })
            .then((data) => {
                console.log(`Movie ${movieId} rated: ${rating ? "Like" : "Dislike"}`);
                if (typeof window.showNotification === "function") {
                    window.showNotification(`Movie ${rating ? "liked" : "disliked"}!`, "success");
                }
            })
            .catch((error) => {
                console.error("Error rating movie:", error);

                // Handle network errors gracefully
                if (!navigator.onLine) {
                    if (typeof window.submitOfflineRating === "function") {
                        window.submitOfflineRating(movieId, rating);
                    } else if (typeof window.showNotification === "function") {
                        window.showNotification("Network error. Please try again.", "error");
                    } else {
                        alert("Network error. Please try again.");
                    }
                } else {
                    if (typeof window.showNotification === "function") {
                        window.showNotification("Failed to rate movie. Please try again.", "error");
                    } else {
                        alert("Failed to rate movie. Please try again later.");
                    }
                }
            });
    }

    /**
     * Fetch current user ratings for all movies on the page
     */
    function fetchCurrentRatings() {
        // Get both movie cards and movie detail page
        const movieCards = document.querySelectorAll(".movie-card[data-movie-id]");
        const movieDetailPage = document.querySelector(".movie-detail-page[data-movie-id]");

        const movieContainers = [...movieCards];
        if (movieDetailPage) {
            movieContainers.push(movieDetailPage);
        }

        movieContainers.forEach((container) => {
            const movieId = container.getAttribute("data-movie-id");
            if (!movieId) return;

            fetch(`/movies/${movieId}/rating`, {
                method: "GET",
                credentials: "same-origin",
            })
                .then((response) => {
                    if (!response.ok) {
                        throw new Error(`HTTP error! Status: ${response.status}`);
                    }
                    return response.json();
                })
                .then((data) => {
                    if (data.user_rating !== null) {
                        // User has rated this movie
                        const buttonType = data.user_rating.rating ? "like" : "dislike";
                        const button = container.querySelector(
                            `.button--vote[data-action="${buttonType}"]`
                        );
                        if (button) {
                            button.classList.add("button--active");
                        }
                    }
                })
                .catch((error) => {
                    console.error("Error fetching rating:", error);
                });
        });
    }
});
