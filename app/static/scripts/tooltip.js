document.addEventListener("DOMContentLoaded", function () {
    const placeholders = document.querySelectorAll('.streaming-logo--placeholder');
    
    // Add events to each placeholder
    placeholders.forEach(placeholder => {
        placeholder.addEventListener('mouseenter', positionTooltip);
        placeholder.addEventListener('mousemove', positionTooltip);
    });
    
    // Handle window scroll and resize to reposition tooltips
    window.addEventListener('scroll', updateAllTooltips);
    window.addEventListener('resize', updateAllTooltips);
    
    // Function to update all visible tooltips
    function updateAllTooltips() {
        const visiblePlaceholders = document.querySelectorAll('.streaming-logo--placeholder:hover');
        visiblePlaceholders.forEach(placeholder => {
            positionTooltip({ currentTarget: placeholder });
        });
    }
    
    // Function to position tooltip and arrow
    function positionTooltip(event) {
        const placeholder = event.currentTarget;
        const rect = placeholder.getBoundingClientRect();
        
        // Create tooltip dimensions
        const tooltipWidth = 170; // Approximate width based on text
        const tooltipHeight = 30; // Approximate height
        
        // Calculate positions that ensure tooltip is fully visible
        let topPosition = rect.top - tooltipHeight - 10;
        let leftPosition = rect.left - tooltipWidth/2 + rect.width/2;
        
        // Make sure tooltip stays within viewport
        if (leftPosition < 10) leftPosition = 10;
        if (leftPosition + tooltipWidth > window.innerWidth - 10) {
            leftPosition = window.innerWidth - tooltipWidth - 10;
        }
        
        // If tooltip would go off top of screen, position it below the element
        if (topPosition < 10) {
            topPosition = rect.bottom + 10;
            // Update arrow to point up instead of down
            placeholder.style.setProperty('--arrow-direction', 'up');
        } else {
            placeholder.style.setProperty('--arrow-direction', 'down');
        }
        
        // Set the position CSS variables
        placeholder.style.setProperty('--tooltip-top', topPosition + 'px');
        placeholder.style.setProperty('--tooltip-left', leftPosition + 'px');
        
        // Position arrow
        const arrowTop = (placeholder.style.getPropertyValue('--arrow-direction') === 'up') 
            ? rect.bottom + 5 
            : rect.top - 5;
        
        placeholder.style.setProperty('--tooltip-arrow-top', arrowTop + 'px');
        placeholder.style.setProperty('--tooltip-arrow-left', (rect.left + rect.width/2) + 'px');
    }
}); 