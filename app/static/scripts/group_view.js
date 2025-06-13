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

    window.addEventListener("scroll", () => {
        if (window.scrollY < SCROLL_THRESHOLD) {
            fetchOlder();
        }
    });

    attachRemoveEvents();
})();
