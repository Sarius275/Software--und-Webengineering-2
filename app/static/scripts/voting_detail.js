document.addEventListener("DOMContentLoaded", function () {
    const votingForm = document.getElementById("voting-form");
    const submitButton = votingForm.querySelector('button[type="submit"]');

    if (!votingForm) return;

    function validateUniquePoints() {
        const selects = votingForm.querySelectorAll(".voting-points-selector__select");
        const values = Array.from(selects).map((select) => parseInt(select.value));
        const uniqueValues = new Set(values);

        return uniqueValues.size === values.length;
    }

    function showValidationError(message) {
        const existingError = document.querySelector(".voting-error");
        if (existingError) {
            existingError.remove();
        }

        const errorDiv = document.createElement("div");
        errorDiv.className = "voting-error";
        errorDiv.style.cssText = `
            background-color: var(--color-danger-bg);
            border: 1px solid var(--color-danger-border);
            color: var(--color-text-primary);
            padding: var(--spacing-md);
            border-radius: var(--border-radius-md);
            margin-bottom: var(--spacing-lg);
            text-align: center;
        `;
        errorDiv.textContent = message;

        const votingGrid = document.querySelector(".voting-grid");
        votingGrid.parentNode.insertBefore(errorDiv, votingGrid);

        errorDiv.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    votingForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        if (!validateUniquePoints()) {
            showValidationError(
                "Each movie must have a different point value. Please adjust your selections."
            );
            return;
        }

        const existingError = document.querySelector(".voting-error");
        if (existingError) {
            existingError.remove();
        }

        const originalText = submitButton.textContent;
        submitButton.disabled = true;
        submitButton.textContent = "Submitting...";

        try {
            const selects = votingForm.querySelectorAll(".voting-points-selector__select");
            const votes = {};

            selects.forEach((select) => {
                const movieId = select.name.replace("movie_", "");
                votes[movieId] = parseInt(select.value);
            });

            console.log("JSON data being sent:", votes);

            const response = await fetch(votingForm.action, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ votes: votes }),
                credentials: "same-origin",
            });

            if (response.ok) {
                if (typeof window.showNotification === "function") {
                    window.showNotification("Votes submitted successfully!", "success");
                }

                setTimeout(() => {
                    window.location.reload();
                }, 1000);
            } else {
                let errorMessage = "Failed to submit votes. Please try again.";

                try {
                    const errorData = await response.json();
                    if (errorData.error) {
                        errorMessage = errorData.error;
                    }
                } catch (parseError) {
                    console.error("Error parsing response:", parseError);
                }

                showValidationError(errorMessage);
            }
        } catch (error) {
            console.error("Network error:", error);
            showValidationError("Network error. Please check your connection and try again.");
        } finally {
            submitButton.disabled = false;
            submitButton.textContent = originalText;
        }
    });

    const selects = votingForm.querySelectorAll(".voting-points-selector__select");

    function updateVisualIndicators() {
        const allSelects = Array.from(selects);
        const usedValues = new Set();

        allSelects.forEach((select) => {
            if (select.value !== "") {
                usedValues.add(select.value);
            }
        });

        allSelects.forEach((select) => {
            const options = Array.from(select.options);
            options.forEach((option) => {
                if (
                    option.value !== "" &&
                    usedValues.has(option.value) &&
                    option.value !== select.value
                ) {
                    option.style.backgroundColor = "rgba(255, 193, 7, 0.2)";
                    option.style.color = "var(--color-warning)";
                    option.style.fontWeight = "500";
                } else {
                    option.style.backgroundColor = "";
                    option.style.color = "";
                    option.style.fontWeight = "";
                }
            });
        });
    }

    function autoSwapPoints(changedSelect, newValue) {
        const allSelects = Array.from(selects);
        const conflictingSelect = allSelects.find(
            (select) => select !== changedSelect && select.value === newValue
        );

        if (conflictingSelect) {
            const previousValue = changedSelect.getAttribute("data-previous-value") || "1";

            conflictingSelect.value = previousValue;

            conflictingSelect.style.borderColor = "";
            changedSelect.style.borderColor = "";

            updateVisualIndicators();

            // if (typeof window.showNotification === 'function') {
            //     window.showNotification(
            //         `Points automatically swapped between movies to avoid conflicts`,
            //         'info',
            //         2000
            //     );
            // }
        }
    }

    selects.forEach((select) => {
        select.setAttribute("data-previous-value", select.value);

        select.addEventListener("change", function () {
            const existingError = document.querySelector(".voting-error");
            if (existingError) {
                existingError.remove();
            }

            const currentValue = this.value;
            const previousValue = this.getAttribute("data-previous-value");

            if (currentValue !== "") {
                autoSwapPoints(this, currentValue);
            }

            this.setAttribute("data-previous-value", currentValue);

            updateVisualIndicators();

            const allSelects = Array.from(selects);
            let hasConflicts = false;

            allSelects.forEach((otherSelect) => {
                if (
                    otherSelect !== this &&
                    otherSelect.value === currentValue &&
                    currentValue !== ""
                ) {
                    otherSelect.style.borderColor = "var(--color-danger)";
                    this.style.borderColor = "var(--color-danger)";
                    hasConflicts = true;
                } else if (!hasConflicts) {
                    otherSelect.style.borderColor = "";
                    this.style.borderColor = "";
                }
            });
        });
    });

    updateVisualIndicators();
});
