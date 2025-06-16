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

    // Enhanced real-time validation and auto-swapping
    const selects = votingForm.querySelectorAll('.voting-points-selector__select');
    
    // Function to update visual indicators for all selects
    function updateVisualIndicators() {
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
    
    // Function to auto-swap points when conflict occurs
    function autoSwapPoints(changedSelect, newValue) {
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
            updateVisualIndicators();
            
            // Show a subtle notification about the swap
            // if (typeof window.showNotification === 'function') {
            //     window.showNotification(
            //         `Points automatically swapped between movies to avoid conflicts`, 
            //         'info', 
            //         2000
            //     );
            // }
        }
    }
    
    selects.forEach(select => {
        // Store initial value
        select.setAttribute('data-previous-value', select.value);
        
        select.addEventListener('change', function() {
            // Remove any existing error when user makes changes
            const existingError = document.querySelector('.voting-error');
            if (existingError) {
                existingError.remove();
            }

            const currentValue = this.value;
            const previousValue = this.getAttribute('data-previous-value');
            
            // Auto-swap if there's a conflict
            if (currentValue !== '') {
                autoSwapPoints(this, currentValue);
            }
            
            // Update the stored previous value
            this.setAttribute('data-previous-value', currentValue);
            
            // Update visual indicators for all selects
            updateVisualIndicators();
            
            // Check for any remaining duplicates and highlight them
            const allSelects = Array.from(selects);
            let hasConflicts = false;
            
            allSelects.forEach(otherSelect => {
                if (otherSelect !== this && otherSelect.value === currentValue && currentValue !== '') {
                    otherSelect.style.borderColor = 'var(--color-danger)';
                    this.style.borderColor = 'var(--color-danger)';
                    hasConflicts = true;
                } else if (!hasConflicts) {
                    otherSelect.style.borderColor = '';
                    this.style.borderColor = '';
                }
            });
        });
    });
    
    // Initialize visual indicators on page load
    updateVisualIndicators();
}); 