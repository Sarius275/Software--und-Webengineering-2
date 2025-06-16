(() => {
    const feed = document.getElementById("suggestion-feed");
    if (!feed || !window.GROUP_ID) return;

    let offset = feed.children.length;
    const LIMIT = 20;
    let loading = false;
    let allLoaded = false;

    // Initialize the page
    document.addEventListener('DOMContentLoaded', function() {
        initializeModals();
        initializeVotingActions();
        initializeGroupActions();
        loadVotingProgress();
        attachNominationEvents();
        attachRemoveEvents();
    });

    // Modal management
    function initializeModals() {
        // Create voting modal
        const createVotingBtn = document.getElementById('create-voting-btn');
        const createVotingModal = document.getElementById('create-voting-modal');
        const closeVotingModal = document.getElementById('close-voting-modal');
        const cancelVoting = document.getElementById('cancel-voting');
        const createVotingForm = document.getElementById('create-voting-form');

        if (createVotingBtn) {
            createVotingBtn.addEventListener('click', () => {
                showModal(createVotingModal);
                setMinimumDate();
            });
        }

        if (closeVotingModal) {
            closeVotingModal.addEventListener('click', () => hideModal(createVotingModal));
        }

        if (cancelVoting) {
            cancelVoting.addEventListener('click', () => hideModal(createVotingModal));
        }

        if (createVotingForm) {
            createVotingForm.addEventListener('submit', handleCreateVoting);
        }

        // Voting detail modal
        const votingDetailModal = document.getElementById('voting-detail-modal');
        const closeVotingDetailModal = document.getElementById('close-voting-detail-modal');

        if (closeVotingDetailModal) {
            closeVotingDetailModal.addEventListener('click', () => hideModal(votingDetailModal));
        }

        // Invite modal
        const inviteBtn = document.getElementById('invite-group-btn');
        const inviteModal = document.getElementById('invite-modal');
        const closeInviteModal = document.getElementById('close-invite-modal');
        const copyInviteBtn = document.getElementById('copy-invite-btn');

        if (inviteBtn) {
            inviteBtn.addEventListener('click', handleInviteGroup);
        }

        if (closeInviteModal) {
            closeInviteModal.addEventListener('click', () => hideModal(inviteModal));
        }

        if (copyInviteBtn) {
            copyInviteBtn.addEventListener('click', copyInviteLink);
        }

        // Close modals when clicking outside
        document.querySelectorAll('.modal-overlay').forEach(modal => {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    hideModal(modal);
                }
            });
        });
    }

    function showModal(modal) {
        if (modal) {
            modal.style.display = 'flex';
            modal.classList.add('is-visible');
            document.body.style.overflow = 'hidden';
        }
    }

    function hideModal(modal) {
        if (modal) {
            modal.classList.remove('is-visible');
            document.body.style.overflow = '';
            setTimeout(() => {
                modal.style.display = 'none';
            }, 300);
        }
    }

    function setMinimumDate() {
        const endDateInput = document.getElementById('voting-end-date');
        if (endDateInput) {
            const tomorrow = new Date();
            tomorrow.setDate(tomorrow.getDate() + 1);
            endDateInput.min = tomorrow.toISOString().split('T')[0];
        }
    }

    // Voting actions
    function initializeVotingActions() {
        // View voting buttons
        document.querySelectorAll('.view-voting-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const votingId = e.target.getAttribute('data-voting-id');
                openVotingModal(votingId);
            });
        });

        // End voting buttons
        document.querySelectorAll('.end-voting-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const votingId = e.target.getAttribute('data-voting-id');
                endVotingEarly(votingId);
            });
        });
    }

    function initializeGroupActions() {
        // Leave group button
        const leaveGroupBtn = document.getElementById('leave-group-btn');
        if (leaveGroupBtn) {
            leaveGroupBtn.addEventListener('click', handleLeaveGroup);
        }
    }

    async function handleCreateVoting(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const endDate = formData.get('end_date');
        
        if (!endDate) {
            showNotification('Please select an end date', 'error');
            return;
        }

        const submitBtn = e.target.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        
        // Show loading state
        submitBtn.textContent = 'Creating...';
        submitBtn.disabled = true;

        try {
            const response = await fetch(`/groups/${window.GROUP_ID}/create-voting`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ end_date: endDate }),
                credentials: 'same-origin'
            });

            const data = await response.json();

            if (response.ok) {
                showNotification('Voting created successfully!', 'success');
                hideModal(document.getElementById('create-voting-modal'));
                
                // Refresh the voting section
                await refreshVotingSection();
                
                // Reset form
                e.target.reset();
            } else {
                showNotification(data.error || 'Failed to create voting', 'error');
            }
        } catch (error) {
            console.error('Error creating voting:', error);
            showNotification('Network error occurred', 'error');
        } finally {
            // Reset button state
            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        }
    }

    async function openVotingModal(votingId) {
        const modal = document.getElementById('voting-detail-modal');
        const content = document.getElementById('voting-modal-content');
        const title = document.getElementById('voting-modal-title');
        
        // Show modal and loading state
        showModal(modal);
        content.innerHTML = '<div class="modal-loading"><div class="skeleton skeleton-title"></div><div class="skeleton skeleton-text"></div><div class="skeleton skeleton-text"></div></div>';
        title.textContent = 'Loading...';

        try {
            const response = await fetch(`/votings/${votingId}`, {
                headers: { 'Accept': 'text/html' },
                credentials: 'same-origin'
            });

            if (response.ok) {
                const html = await response.text();
                
                // Parse the response to extract the voting content
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');
                
                // Look for the main content (form and movies)
                const votingForm = doc.querySelector('#voting-form');
                const heroSection = doc.querySelector('.hero');
                
                if (votingForm) {
                    // Extract the hero content for title
                    let heroContent = '';
                    if (heroSection) {
                        heroContent = '<div class="voting-modal-hero">' + heroSection.innerHTML + '</div>';
                    }
                    
                    // Set the content with both hero and form
                    content.innerHTML = heroContent + votingForm.outerHTML;
                    title.textContent = 'Voting Session';
                    
                    // Initialize voting form in modal
                    initializeVotingForm();
                } else {
                    content.innerHTML = '<p>Unable to load voting details.</p>';
                }
            } else {
                content.innerHTML = '<p>Failed to load voting details.</p>';
                showNotification('Failed to load voting details', 'error');
            }
        } catch (error) {
            console.error('Error loading voting:', error);
            content.innerHTML = '<p>Network error occurred.</p>';
            showNotification('Network error occurred', 'error');
        }
    }

    function initializeVotingForm() {
        const votingForm = document.querySelector('#voting-modal-content form');
        if (!votingForm) return;

        votingForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            // Validate unique points
            if (!validateUniquePoints(votingForm)) {
                showNotification('Each movie must have a different point value', 'error');
                return;
            }

            const submitButton = votingForm.querySelector('button[type="submit"]');
            const originalText = submitButton.textContent;
            submitButton.disabled = true;
            submitButton.textContent = 'Submitting...';

            try {
                // Collect votes
                const selects = votingForm.querySelectorAll('.voting-points-selector__select');
                const votes = {};
                
                selects.forEach(select => {
                    const movieId = select.name.replace('movie_', '');
                    votes[movieId] = parseInt(select.value);
                });
                
                const response = await fetch(votingForm.action, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ votes: votes }),
                    credentials: 'same-origin'
                });

                if (response.ok) {
                    showNotification('Votes submitted successfully!', 'success');
                    hideModal(document.getElementById('voting-detail-modal'));
                    
                    // Refresh voting section
                    await refreshVotingSection();
                } else {
                    const errorData = await response.json();
                    showNotification(errorData.error || 'Failed to submit votes', 'error');
                }
            } catch (error) {
                console.error('Network error:', error);
                showNotification('Network error occurred', 'error');
            } finally {
                submitButton.disabled = false;
                submitButton.textContent = originalText;
            }
        });

        // Enhanced real-time validation and auto-swapping for modal
        const selects = votingForm.querySelectorAll('.voting-points-selector__select');
        
        // Function to update visual indicators for all selects in modal
        function updateModalVisualIndicators() {
            const allSelects = Array.from(selects);
            const usedValues = new Set();
            
            // First pass: collect all used values
            allSelects.forEach(select => {
                if (select.value !== '') {
                    usedValues.add(select.value);
                }
            });
            
            // Second pass: update visual indicators
            allSelects.forEach(select => {
                const options = Array.from(select.options);
                options.forEach(option => {
                    if (option.value !== '' && usedValues.has(option.value) && option.value !== select.value) {
                        // This option is used by another movie
                        option.style.backgroundColor = 'rgba(255, 193, 7, 0.2)';
                        option.style.color = 'var(--color-warning)';
                        option.style.fontWeight = '500';
                    } else {
                        // Reset styles
                        option.style.backgroundColor = '';
                        option.style.color = '';
                        option.style.fontWeight = '';
                    }
                });
            });
        }
        
        // Function to auto-swap points when conflict occurs in modal
        function autoSwapModalPoints(changedSelect, newValue) {
            const allSelects = Array.from(selects);
            const conflictingSelect = allSelects.find(select => 
                select !== changedSelect && select.value === newValue
            );
            
            if (conflictingSelect) {
                // Get the previous value of the changed select
                const previousValue = changedSelect.getAttribute('data-previous-value') || '1';
                
                // Swap the values
                conflictingSelect.value = previousValue;
                
                // Remove validation errors since we auto-fixed the conflict
                conflictingSelect.style.borderColor = '';
                changedSelect.style.borderColor = '';
                
                // Update visual indicators
                updateModalVisualIndicators();
                
                // Show a subtle notification about the swap
                // showNotification(
                //     'Points automatically swapped between movies to avoid conflicts', 
                //     'info'
                // );
            }
        }
        
        selects.forEach(select => {
            // Store initial value
            select.setAttribute('data-previous-value', select.value);
            
            select.addEventListener('change', function() {
                const currentValue = this.value;
                const previousValue = this.getAttribute('data-previous-value');
                
                // Auto-swap if there's a conflict
                if (currentValue !== '') {
                    autoSwapModalPoints(this, currentValue);
                }
                
                // Update the stored previous value
                this.setAttribute('data-previous-value', currentValue);
                
                // Update visual indicators for all selects
                updateModalVisualIndicators();
                
                // Check for any remaining duplicates and highlight them
                validatePointSelection(selects, this);
            });
        });
        
        // Initialize visual indicators on modal load
        updateModalVisualIndicators();
    }

    function validateUniquePoints(form) {
        const selects = form.querySelectorAll('.voting-points-selector__select');
        const values = Array.from(selects).map(select => parseInt(select.value));
        const uniqueValues = new Set(values);
        return uniqueValues.size === values.length;
    }

    function validatePointSelection(allSelects, currentSelect) {
        const currentValue = currentSelect.value;
        
        allSelects.forEach(otherSelect => {
            if (otherSelect !== currentSelect && otherSelect.value === currentValue && currentValue !== '') {
                otherSelect.style.borderColor = 'var(--color-danger)';
                currentSelect.style.borderColor = 'var(--color-danger)';
            } else {
                otherSelect.style.borderColor = '';
                currentSelect.style.borderColor = '';
            }
        });
    }

    async function endVotingEarly(votingId) {
        if (!confirm('Are you sure you want to end this voting early? This action cannot be undone.')) {
            return;
        }

        try {
            const response = await fetch(`/votings/${votingId}/end`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'same-origin'
            });

            const data = await response.json();

            if (response.ok) {
                showNotification('Voting ended successfully!', 'success');
                await refreshVotingSection();
            } else {
                showNotification(data.error || 'Failed to end voting', 'error');
            }
        } catch (error) {
            console.error('Error ending voting:', error);
            showNotification('Network error occurred', 'error');
        }
    }

    async function handleInviteGroup() {
        const modal = document.getElementById('invite-modal');
        const input = document.getElementById('invite-link-input');
        
        try {
            const response = await fetch(`/groups/${window.GROUP_ID}/invite-token`, {
                method: 'POST',
                credentials: 'same-origin'
            });

            if (response.ok) {
                const data = await response.json();
                input.value = data.invite_link;
                showModal(modal);
                input.select();
            } else {
                showNotification('Failed to create invite link', 'error');
            }
        } catch (error) {
            console.error('Error creating invite:', error);
            showNotification('Network error occurred', 'error');
        }
    }

    async function copyInviteLink() {
        const input = document.getElementById('invite-link-input');
        
        try {
            await navigator.clipboard.writeText(input.value);
            showNotification('Invite link copied to clipboard!', 'success');
        } catch (error) {
            console.error('Error copying to clipboard:', error);
            showNotification('Failed to copy invite link', 'error');
        }
    }

    async function handleLeaveGroup() {
        const groupId = document.getElementById('leave-group-btn').getAttribute('data-group-id');
        
        if (!confirm('Are you sure you want to leave this group?')) {
            return;
        }

        try {
            const response = await fetch(`/groups/${groupId}/leave`, {
                method: 'POST',
                credentials: 'same-origin'
            });

            if (response.ok) {
                showNotification('You have left the group', 'success');
                // Redirect to groups page
                setTimeout(() => {
                    window.location.href = '/groups';
                }, 1000);
            } else {
                showNotification('Failed to leave group', 'error');
            }
        } catch (error) {
            console.error('Error leaving group:', error);
            showNotification('Network error occurred', 'error');
        }
    }

    async function refreshVotingSection() {
        const votingContent = document.getElementById('voting-content');
        const votingLoading = document.getElementById('voting-loading');
        
        // Show loading state
        votingLoading.style.display = 'block';
        votingContent.style.display = 'none';

        try {
            // Reload the page to get updated voting data
            // In a more sophisticated app, this would be an API call
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } catch (error) {
            console.error('Error refreshing voting section:', error);
            votingLoading.style.display = 'none';
            votingContent.style.display = 'block';
        }
    }

    async function loadVotingProgress() {
        // Load progress for each voting card
        document.querySelectorAll('.voting-card').forEach(async (card) => {
            const votingId = card.getAttribute('data-voting-id');
            const progressStats = card.querySelector('.voting-progress__stats');
            const progressBar = card.querySelector('.voting-progress__fill');
            
            if (progressStats && progressBar) {
                try {
                    // This would typically be an API call to get current progress
                    // For now, we'll use the server-rendered data
                } catch (error) {
                    console.error('Error loading progress:', error);
                }
            }
        });
    }

    // Movie suggestion functions
    async function fetchOlder() {
        if (loading || allLoaded) return;
        loading = true;
        
        const suggestionsLoading = document.getElementById('suggestions-loading');
        suggestionsLoading.style.display = 'block';

        try {
            const response = await fetch(
                `/groups/${window.GROUP_ID}/movie-suggestions?offset=${offset}&limit=${LIMIT}`,
                { credentials: "same-origin" }
            );
            
            if (!response.ok) throw new Error("HTTP " + response.status);
            
            const json = await response.json();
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
            showNotification("Error loading suggestions", "error");
        } finally {
            loading = false;
            suggestionsLoading.style.display = 'none';
        }
    }

    function prependSuggestions(items) {
        items.forEach((item) => {
            const suggestionElement = createSuggestionElement(item);
            feed.prepend(suggestionElement);
        });
        
        updateSuggestionsCount();
    }

    function createSuggestionElement(item) {
        const container = document.createElement("div");
        container.className = "suggestion-item";
        container.setAttribute("data-movie-id", item.movie.movie_id);
        
        container.innerHTML = `
            <div class="suggestion-item__user">
                <img src="/static/images/${item.user.profile_picture || '1.webp'}" 
                     alt="${item.user.username}" 
                     class="suggestion-item__avatar">
                <span class="suggestion-item__username">${item.user.username}</span>
            </div>
            <div class="suggestion-item__movie">
                <!-- Movie card would be rendered here -->
            </div>
        `;
        
        return container;
    }

    function updateSuggestionsCount() {
        const countElement = document.getElementById('suggestions-count');
        const count = feed.children.length;
        if (countElement) {
            countElement.textContent = `${count} suggestion${count !== 1 ? 's' : ''}`;
        }
    }

    async function removeSuggestion(movieId) {
        try {
            const response = await fetch("/groups/remove-movie", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ group_id: window.GROUP_ID, movie_id: movieId }),
                credentials: "same-origin",
            });
            
            if (!response.ok) {
                const json = await response.json().catch(() => null);
                const msg = (json && json.error) || "Failed to remove suggestion";
                throw new Error(msg);
            }
            
            showNotification("Suggestion removed", "success");
            updateSuggestionsCount();
        } catch (err) {
            console.error(err);
            showNotification(err.message, "error");
        }
    }

    function attachRemoveEvents() {
        document.querySelectorAll(".remove-suggestion-btn").forEach((btn) => {
            const movieId = btn.getAttribute("data-movie-id");
            if (!movieId) return;
            
            btn.addEventListener("click", async () => {
                await removeSuggestion(movieId);
                btn.closest(".suggestion-item")?.remove();
            }, { once: true });
        });
    }

    async function checkMovieInVoting(votingId, movieId) {
        try {
            const response = await fetch(`/votings/${votingId}/check-movie/${movieId}`, {
                method: "GET",
                credentials: "same-origin",
            });

            if (response.ok) {
                return await response.json();
            } else {
                console.error("Error checking movie in voting:", response.status);
                return null;
            }
        } catch (error) {
            console.error("Error checking movie in voting:", error);
            return null;
        }
    }

    async function updateVotingOptions(modal, movieId) {
        const votingOptions = modal.querySelectorAll(".voting-option-btn");
        
        // Check each voting option for this movie
        for (const optionBtn of votingOptions) {
            const votingId = optionBtn.getAttribute("data-voting-id");
            if (!votingId) continue;

            const checkResult = await checkMovieInVoting(votingId, movieId);
            
            if (checkResult) {
                if (!checkResult.can_nominate) {
                    // Disable the button and show why
                    optionBtn.disabled = true;
                    optionBtn.style.opacity = '0.5';
                    optionBtn.style.cursor = 'not-allowed';
                    optionBtn.style.backgroundColor = 'var(--color-border)';
                    optionBtn.style.color = 'var(--color-text-muted)';
                    
                    // Update the button text to show why it's disabled
                    const infoDiv = optionBtn.querySelector('.voting-option-info');
                    if (infoDiv) {
                        const titleSpan = infoDiv.querySelector('.voting-option-title');
                        if (titleSpan && checkResult.movie_already_nominated) {
                            titleSpan.textContent += ' (Already nominated)';
                        } else if (titleSpan && checkResult.user_already_nominated) {
                            titleSpan.textContent += ' (You already nominated)';
                        }
                    }
                } else {
                    // Ensure button is enabled
                    optionBtn.disabled = false;
                    optionBtn.style.opacity = '1';
                    optionBtn.style.cursor = 'pointer';
                }
            }
        }
    }

    async function nominateMovie(votingId, movieId) {
        try {
            // First check if the movie can be nominated
            const checkResult = await checkMovieInVoting(votingId, movieId);
            
            if (checkResult && !checkResult.can_nominate) {
                showNotification(checkResult.message, "error");
                return;
            }

            const response = await fetch("/votings/nominate-movie", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ voting_id: votingId, movie_id: movieId }),
            });

            const data = await response.json();

            if (response.ok) {
                showNotification("Movie nominated successfully!", "success");
                // Refresh the page to update UI
                setTimeout(() => window.location.reload(), 1000);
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
            
            btn.addEventListener("click", async (e) => {
                e.preventDefault();
                const modal = document.getElementById(`voting-modal-${movieId}`);
                if (modal) {
                    // Check voting availability for this movie before showing modal
                    await updateVotingOptions(modal, movieId);
                    showModal(modal);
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
                
                const modal = document.getElementById(`voting-modal-${movieId}`);
                if (modal) {
                    hideModal(modal);
                }
            });
        });

        // Handle modal close buttons
        document.querySelectorAll(".voting-modal-close").forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.preventDefault();
                const modal = btn.closest('.voting-selection-modal');
                if (modal) {
                    hideModal(modal);
                }
            });
        });
    }

    // Scroll handling for infinite loading
    const SCROLL_THRESHOLD = 150;
    window.addEventListener("scroll", () => {
        if (window.scrollY < SCROLL_THRESHOLD) {
            fetchOlder();
        }
    });

    // Make showNotification globally available if not already
    if (typeof window.showNotification !== 'function') {
        window.showNotification = function(message, type = 'info') {
            console.log(`${type.toUpperCase()}: ${message}`);
        };
    }
})();
