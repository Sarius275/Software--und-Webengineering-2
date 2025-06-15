(() => {
    const feed = document.getElementById("suggestion-feed");
    if (!feed || !window.GROUP_ID) return;

    let offset = feed.children.length;
    const LIMIT = 20;
    let loading = false;
    let allLoaded = false;

    async function fetchOlder() {
        if (loading || allLoaded) return;
        loading = true;
        try {
            const res = await fetch(
                `/groups/${GROUP_ID}/movie-suggestions?offset=${offset}&limit=${LIMIT}`,
                {
                    credentials: "same-origin",
                }
            );
            if (!res.ok) throw new Error("HTTP " + res.status);
            const json = await res.json();
            const suggestions = json.suggestions || [];
            if (!suggestions.length) {
                allLoaded = true;
                return;
            }
            offset += suggestions.length;
            prependSuggestions(suggestions);
            attachRemoveEvents();
            attachNominationEvents();
        } catch (err) {
            console.error("Error loading older suggestions:", err);
        } finally {
            loading = false;
        }
    }

    function prependSuggestions(items) {
        items.forEach((item) => {
            const container = document.createElement("div");
            container.className = "suggestion-item";
            container.style.cssText = "display:flex;gap:var(--spacing-md);align-items:flex-start;";
            const avatar = document.createElement("img");
            avatar.src = `/static/images/${item.user.profile_picture || "1.webp"}`;
            avatar.alt = item.user.username;
            avatar.style.cssText =
                "width:40px;height:40px;border-radius:50%;object-fit:cover;flex-shrink:0;";
            container.appendChild(avatar);

            const body = document.createElement("div");
            body.style.cssText = "flex:1;display:flex;flex-direction:column;gap:var(--spacing-sm);";
            const username = document.createElement("span");
            username.textContent = item.user.username;
            username.style.cssText =
                "font-size:var(--font-size-md);color:var(--color-text-primary);font-weight:500;";
            body.appendChild(username);

            const link = document.createElement("a");
            link.href = `/movies/movie/${item.movie.movie_id}`;
            link.textContent = item.movie.title;
            link.style.cssText = "color:var(--color-primary);text-decoration:underline;";
            body.appendChild(link);

            container.appendChild(body);

            const canRemove =
                window.CURRENT_USER_ID && window.CURRENT_USER_ID === item.user.user_id;
            if (canRemove) {
                const removeBtn = document.createElement("button");
                removeBtn.className = "button button--icon remove-suggestion-btn";
                removeBtn.title = "Remove suggestion";
                removeBtn.innerHTML = `<img src="/static/icons/icon-leave.svg" alt="Remove" class="icon icon--md" />`;
                removeBtn.style.cssText = "flex-shrink:0;";
                removeBtn.setAttribute("data-movie-id", item.movie.movie_id);
                removeBtn.addEventListener("click", async () => {
                    await removeSuggestion(item.movie.movie_id);
                    container.remove();
                });
                container.appendChild(removeBtn);
            }
            feed.prepend(container);
        });
    }

    async function removeSuggestion(movieId) {
        try {
            const res = await fetch("/groups/remove-movie", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ group_id: GROUP_ID, movie_id: movieId }),
                credentials: "same-origin",
            });
            if (!res.ok) {
                const json = await res.json().catch(() => null);
                const msg = (json && json.error) || "Failed to remove suggestion";
                throw new Error(msg);
            }
            if (typeof window.showNotification === "function") {
                window.showNotification("Suggestion removed", "success");
            }
        } catch (err) {
            console.error(err);
            if (typeof window.showNotification === "function") {
                window.showNotification(err.message, "error");
            } else {
                alert(err.message);
            }
        }
    }

    const SCROLL_THRESHOLD = 150;
    const container = document.documentElement;

    function attachRemoveEvents() {
        document.querySelectorAll(".remove-suggestion-btn").forEach((btn) => {
            const movieId = btn.getAttribute("data-movie-id");
            if (!movieId) return;
            btn.addEventListener(
                "click",
                async () => {
                    await removeSuggestion(movieId);
                    btn.closest(".suggestion-item")?.remove();
                },
                { once: true }
            );
        });
    }

    attachNominationEvents();

    async function nominateMovie(votingId, movieId) {
        try {
            const res = await fetch("/votings/nominate-movie", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ voting_id: votingId, movie_id: movieId }),
            });

            const data = await res.json();

            if (res.ok) {
                showNotification("Movie nominated successfully!", "success");
                // Reload the page to update the UI
                window.location.reload();
            } else {
                showNotification(data.error || "Failed to nominate movie", "error");
            }
        } catch (error) {
            console.error("Error nominating movie:", error);
            showNotification("Network error occurred", "error");
        }
    }

    function attachNominationEvents() {
        // Handle nomination button clicks (opens modal)
        document.querySelectorAll(".nominate-movie-btn").forEach((btn) => {
            const movieId = btn.getAttribute("data-movie-id");
            if (!movieId) return;
            
            btn.addEventListener("click", (e) => {
                e.preventDefault();
                const modal = document.getElementById(`voting-modal-${movieId}`);
                if (modal) {
                    modal.style.display = 'flex';
                    modal.classList.add('is-visible');
                    document.body.style.overflow = 'hidden'; // Prevent background scrolling
                }
            });
        });

        // Handle voting option selection
        document.querySelectorAll(".voting-option-btn").forEach((btn) => {
            const votingId = btn.getAttribute("data-voting-id");
            const movieId = btn.getAttribute("data-movie-id");
            if (!votingId || !movieId) return;
            
            btn.addEventListener("click", async (e) => {
                e.preventDefault();
                await nominateMovie(votingId, movieId);
                // Close modal after nomination
                const modal = document.getElementById(`voting-modal-${movieId}`);
                if (modal) {
                    closeModal(modal);
                }
            });
        });

        // Handle modal close buttons
        document.querySelectorAll(".voting-modal-close").forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.preventDefault();
                const modal = btn.closest('.voting-selection-modal');
                if (modal) {
                    closeModal(modal);
                }
            });
        });

        // Handle clicking outside modal to close
        document.querySelectorAll(".voting-selection-modal").forEach((modal) => {
            modal.addEventListener("click", (e) => {
                if (e.target === modal) {
                    closeModal(modal);
                }
            });
        });
    }

    function closeModal(modal) {
        modal.classList.remove('is-visible');
        document.body.style.overflow = ''; // Restore scrolling
        setTimeout(() => {
            modal.style.display = 'none';
        }, 300); // Wait for transition to complete
    }

    // Voting creation functionality
    const createVotingForm = document.getElementById("create-voting-form");
    if (createVotingForm) {
        // Set minimum date to tomorrow
        const endDateInput = document.getElementById("voting-end-date");
        if (endDateInput) {
            const tomorrow = new Date();
            tomorrow.setDate(tomorrow.getDate() + 1);
            endDateInput.min = tomorrow.toISOString().split('T')[0];
        }

        createVotingForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            
            const formData = new FormData(createVotingForm);
            const endDate = formData.get("end_date");
            
            if (!endDate) {
                showNotification("Please select an end date", "error");
                return;
            }

            try {
                const res = await fetch(`/groups/${window.GROUP_ID}/create-voting`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ end_date: endDate }),
                });

                const data = await res.json();

                if (res.ok) {
                    showNotification("Voting created successfully!", "success");
                    // Reload the page to show the new voting
                    window.location.reload();
                } else {
                    showNotification(data.error || "Failed to create voting", "error");
                }
            } catch (error) {
                console.error("Error creating voting:", error);
                showNotification("Network error occurred", "error");
            }
        });
    }

    // Make showNotification globally available
    window.showNotification = showNotification;


    // Add CSS for notification animations
    if (!document.querySelector("#notification-styles")) {
        const style = document.createElement("style");
        style.id = "notification-styles";
        style.textContent = `
            @keyframes slideIn {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
            @keyframes slideOut {
                from { transform: translateX(0); opacity: 1; }
                to { transform: translateX(100%); opacity: 0; }
            }
        `;
        document.head.appendChild(style);
    }

    window.addEventListener("scroll", () => {
        if (window.scrollY < SCROLL_THRESHOLD) {
            fetchOlder();
        }
    });

    attachRemoveEvents();

    // End voting functionality
    function attachEndVotingEvents() {
        document.querySelectorAll(".end-voting-btn").forEach((btn) => {
            const votingId = btn.getAttribute("data-voting-id");
            if (!votingId) return;
            
            btn.addEventListener("click", async (e) => {
                e.preventDefault();
                
                // Confirm action
                if (!confirm("Are you sure you want to end this voting early? This action cannot be undone.")) {
                    return;
                }
                
                try {
                    const res = await fetch(`/votings/${votingId}/end`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        credentials: "same-origin"
                    });

                    const data = await res.json();

                    if (res.ok) {
                        showNotification("Voting ended successfully!", "success");
                        // Reload the page to update the UI
                        setTimeout(() => {
                            window.location.reload();
                        }, 1000);
                    } else {
                        showNotification(data.error || "Failed to end voting", "error");
                    }
                } catch (error) {
                    console.error("Error ending voting:", error);
                    showNotification("Network error occurred", "error");
                }
            });
        });
    }

    // Initialize all event handlers
    attachEndVotingEvents();
})();
