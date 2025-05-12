document.addEventListener("DOMContentLoaded", function () {
    const voteButtons = document.querySelectorAll(".button--vote");

    voteButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            const movieCard = this.closest(".movie-card");
            const action = this.getAttribute("data-action");
            
            // If button is already active, deactivate it
            if (this.classList.contains("button--active")) {
                this.classList.remove("button--active");
            } else {
                // Deactivate all vote buttons in this card
                const allVoteButtons = movieCard.querySelectorAll(".button--vote");
                allVoteButtons.forEach(function (btn) {
                    btn.classList.remove("button--active");
                });
                
                // Activate this button
                this.classList.add("button--active");
            }
            
            // Here you would typically send an API request to save the vote
            console.log(`Movie voted: ${action}`);
        });
    });
});