document.addEventListener('DOMContentLoaded', function() {
    const votingForm = document.getElementById('voting-form');
    const submitButton = votingForm.querySelector('button[type="submit"]');
    
    if (!votingForm) return;

    // Validate that all movies have different point values
    function validateUniquePoints() {
        const selects = votingForm.querySelectorAll('.voting-points-selector__select');
        const values = Array.from(selects).map(select => parseInt(select.value));
        const uniqueValues = new Set(values);
        
        return uniqueValues.size === values.length;
    }

    // Show validation error
    function showValidationError(message) {
        // Remove existing error
        const existingError = document.querySelector('.voting-error');
        if (existingError) {
            existingError.remove();
        }

        // Create new error message
        const errorDiv = document.createElement('div');
        errorDiv.className = 'voting-error';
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

        // Insert before the voting grid
        const votingGrid = document.querySelector('.voting-grid');
        votingGrid.parentNode.insertBefore(errorDiv, votingGrid);

        // Scroll to error
        errorDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    // Handle form submission
    votingForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        // Validate unique points
        if (!validateUniquePoints()) {
            showValidationError('Each movie must have a different point value. Please adjust your selections.');
            return;
        }

        // Remove any existing errors
        const existingError = document.querySelector('.voting-error');
        if (existingError) {
            existingError.remove();
        }

        // Disable submit button and show loading
        const originalText = submitButton.textContent;
        submitButton.disabled = true;
        submitButton.textContent = 'Submitting...';

        try {
            // Collect votes as JSON object
            const selects = votingForm.querySelectorAll('.voting-points-selector__select');
            const votes = {};
            
            selects.forEach(select => {
                const movieId = select.name.replace('movie_', '');
                votes[movieId] = parseInt(select.value);
            });
            
            // Debug: Log JSON data
            console.log('JSON data being sent:', votes);
            
            const response = await fetch(votingForm.action, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ votes: votes }),
                credentials: 'same-origin'
            });

            if (response.ok) {
                // Success - show notification and reload page
                if (typeof window.showNotification === 'function') {
                    window.showNotification('Votes submitted successfully!', 'success');
                }
                
                // Reload the page to show updated state
                setTimeout(() => {
                    window.location.reload();
                }, 1000);
            } else {
                // Handle error response
                let errorMessage = 'Failed to submit votes. Please try again.';
                
                try {
                    const errorData = await response.json();
                    if (errorData.error) {
                        errorMessage = errorData.error;
                    }
                } catch (parseError) {
                    console.error('Error parsing response:', parseError);
                }

                showValidationError(errorMessage);
            }
        } catch (error) {
            console.error('Network error:', error);
            showValidationError('Network error. Please check your connection and try again.');
        } finally {
            // Re-enable submit button
            submitButton.disabled = false;
            submitButton.textContent = originalText;
        }
    });

    // Add real-time validation feedback
    const selects = votingForm.querySelectorAll('.voting-points-selector__select');
    selects.forEach(select => {
        select.addEventListener('change', function() {
            // Remove any existing error when user makes changes
            const existingError = document.querySelector('.voting-error');
            if (existingError) {
                existingError.remove();
            }

            // Highlight duplicate selections
            const allSelects = Array.from(selects);
            const currentValue = this.value;
            
            allSelects.forEach(otherSelect => {
                if (otherSelect !== this && otherSelect.value === currentValue && currentValue !== '') {
                    otherSelect.style.borderColor = 'var(--color-danger)';
                    this.style.borderColor = 'var(--color-danger)';
                } else {
                    otherSelect.style.borderColor = '';
                    this.style.borderColor = '';
                }
            });
        });
    });
}); 