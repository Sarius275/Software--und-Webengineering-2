(() => {
    // Cached groups for filtering & current selection context
    let cachedGroups = [];
    let currentMovieId = null;

    function resolveMovieId(target) {
        const card = target.closest(".movie-card[data-movie-id]");
        if (card) return card.getAttribute("data-movie-id");

        const detail = document.querySelector(".movie-detail-page[data-movie-id]");
        if (detail) return detail.getAttribute("data-movie-id");

        return null;
    }

    function getOrCreateModal() {
        let overlay = document.getElementById("add-to-group-modal");
        if (overlay) return overlay;

        overlay = document.createElement("div");
        overlay.id = "add-to-group-modal";
        overlay.className = "modal-overlay";
        overlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: rgba(0, 0, 0, 0.7);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 1000;
            opacity: 0;
            visibility: hidden;
            transition: opacity 0.3s ease, visibility 0.3s ease;
        `;

        overlay.innerHTML = `
            <div class="profile-image-selector" style="max-width:480px; background-color: var(--color-surface); border-radius: var(--border-radius-xl); padding: var(--spacing-xl); border: 1px solid var(--color-border); box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3); width: 90%;">
                <div class="profile-image-selector__header">
                    <h3 class="profile-image-selector__title">Add to Group</h3>
                    <button class="button button--icon" id="close-add-to-group-modal" style="border:none;background:transparent;">
                        <img src="/static/icons/icon-plus.svg" alt="Close" style="transform:rotate(45deg);width:20px;height:20px;" />
                    </button>
                </div>

                <div style="position:relative;margin:var(--spacing-md) 0;">
                    <input type="text" id="group-search-input" placeholder="Search groups..." class="form-input" style="padding-left:32px;" />
                    <img src="/static/icons/icon-search.svg" alt="Search" style="position:absolute;left:var(--spacing-sm);top:50%;width:16px;height:16px;transform:translateY(-50%);opacity:0.6;pointer-events:none;" />
                </div>

                <div id="add-to-group-list" style="display:flex;flex-direction:column;gap:var(--spacing-sm);max-height:300px;overflow-y:auto;"></div>
                <div id="add-to-group-empty" style="display:none;padding:var(--spacing-md);text-align:center;color:var(--color-text-muted);">You are not a member of any groups yet.</div>
            </div>`;

        document.body.appendChild(overlay);

        overlay.addEventListener("click", (evt) => {
            if (evt.target === overlay) hideModal();
        });
        overlay.querySelector("#close-add-to-group-modal").addEventListener("click", hideModal);

        // Live search filtering
        const searchInput = overlay.querySelector("#group-search-input");
        if (searchInput) {
            searchInput.addEventListener("input", () => {
                const term = searchInput.value.trim().toLowerCase();
                const filtered = !term
                    ? cachedGroups
                    : cachedGroups.filter((g) => g.title.toLowerCase().includes(term));
                populateModal(filtered, currentMovieId, true);
            });
        }

        return overlay;
    }

    function showModal() {
        const overlay = getOrCreateModal();
        overlay.style.visibility = "visible";
        overlay.style.opacity = "1";
        document.body.style.overflow = "hidden";
    }

    function hideModal() {
        const overlay = document.getElementById("add-to-group-modal");
        if (!overlay) return;
        overlay.style.opacity = "0";
        overlay.style.visibility = "hidden";
        document.body.style.overflow = "";
    }

    async function fetchGroups() {
        try {
            const res = await fetch("/groups/my", { credentials: "same-origin" });
            if (!res.ok) throw new Error("HTTP " + res.status);
            const json = await res.json();
            return json.groups || [];
        } catch (err) {
            console.error("Error fetching groups:", err);
            return [];
        }
    }

    async function addMovieToGroup(groupId, movieId) {
        try {
            const payload = { group_id: groupId, movie_id: movieId };
            const res = await fetch("/groups/add-movie", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
                credentials: "same-origin",
            });

            if (!res.ok) {
                let message = "Failed to add movie";
                try {
                    const errJson = await res.json();
                    if (errJson && errJson.error) message = errJson.error;
                } catch (_) {
                    /* ignore */
                }

                if (res.status === 409) {
                    message = "Movie has already been suggested in this group";
                }

                throw new Error(message);
            }
            hideModal();
            if (typeof window.showNotification === "function") {
                window.showNotification("Movie added to group!", "success");
            } else {
                alert("Movie added to group!");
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

    function populateModal(groups, movieId, skipCacheUpdate = false) {
        if (!skipCacheUpdate) {
            cachedGroups = groups;
        }
        const list = document.getElementById("add-to-group-list");
        const empty = document.getElementById("add-to-group-empty");
        list.innerHTML = "";
        if (!groups.length) {
            empty.style.display = "block";
            return;
        }
        empty.style.display = "none";
        groups.forEach((g) => {
            const item = document.createElement("button");
            item.type = "button";
            item.className = "group-select-item";
            item.style.cssText =
                "display:flex;align-items:center;width:100%;gap:var(--spacing-md);padding:var(--spacing-sm);border:1px solid var(--color-border);border-radius:var(--border-radius-md);background:none;cursor:pointer;transition:background-color 0.2s ease;";

            // Add hover effect
            item.addEventListener("mouseenter", () => {
                item.style.backgroundColor = "var(--color-hover-over-highlighted)";
            });
            item.addEventListener("mouseleave", () => {
                item.style.backgroundColor = "transparent";
            });

            const avatar = document.createElement("img");
            avatar.src = `/static/images/${g.creator.profile_picture || "1.webp"}`;
            avatar.alt = g.title;
            avatar.style.cssText = "width:32px;height:32px;border-radius:50%;object-fit:cover;";

            const title = document.createElement("span");
            title.textContent = g.title;
            title.style.cssText =
                "flex:1;text-align:left;font-size:var(--font-size-md);color:var(--color-text-primary);";

            item.appendChild(avatar);
            item.appendChild(title);
            item.addEventListener("click", () => addMovieToGroup(g.group_id, movieId));
            list.appendChild(item);
        });
    }

    async function handleAddToGroupClick(evt) {
        evt.preventDefault();
        console.log("Add to group clicked", evt.currentTarget); // Debug log

        if (typeof window.USER_IS_AUTHENTICATED === "boolean" && !window.USER_IS_AUTHENTICATED) {
            if (typeof window.showNotification === "function") {
                window.showNotification("Please log in to add movies to a group", "info");
            } else {
                alert("Please log in to add movies to a group.");
            }
            return;
        }

        const movieId = resolveMovieId(evt.currentTarget);
        console.log("Resolved movie ID:", movieId); // Debug log

        if (!movieId) {
            console.error("Could not determine movie ID");
            return;
        }

        currentMovieId = movieId;

        try {
            getOrCreateModal();
            const groups = await fetchGroups();
            console.log("Fetched groups:", groups); // Debug log
            populateModal(groups, movieId);
            showModal();
        } catch (error) {
            console.error("Error showing add to group modal:", error);
        }
    }

    function attachEventListeners() {
        console.log("Attaching add to group event listeners");
        const buttons = document.querySelectorAll(".add-to-group-btn");
        console.log("Found add to group buttons:", buttons.length);

        buttons.forEach((btn, index) => {
            console.log(`Attaching listener to button ${index + 1}:`, btn);
            // Remove existing listener to avoid duplicates
            btn.removeEventListener("click", handleAddToGroupClick);
            btn.addEventListener("click", handleAddToGroupClick);
        });
    }

    // Initial attachment on DOM ready
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", attachEventListeners);
    } else {
        // DOM is already loaded
        attachEventListeners();
    }

    // Also expose function globally for dynamic content
    window.attachAddToGroupListeners = attachEventListeners;
})();
