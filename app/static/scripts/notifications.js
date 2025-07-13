(function () {
    "use strict";

    /**
     * Display a toast-style notification using the project's design system colors.
     * Falls back silently if the document isn't ready.
     *
     * @param {string} message – Text to display inside the notification.
     * @param {"success"|"error"|"info"|"warning"} [type="info"] – Visual style of the message.
     * @param {number} [duration=4000] – How long to keep the notification visible (ms).
     */
    function showNotification(message, type = "info", duration = 4000) {
        if (!message) return;

        let container = document.getElementById("notification-container");
        if (!container) {
            container = document.createElement("div");
            container.id = "notification-container";
            container.className = "notification-container";
            document.body.appendChild(container);
        }

        const notification = document.createElement("div");
        notification.className = `notification notification--${type}`;
        notification.setAttribute("role", "alert");
        notification.textContent = message;
        container.appendChild(notification);

        setTimeout(() => {
            notification.classList.add("notification--hide");
            notification.addEventListener("animationend", () => notification.remove(), {
                once: true,
            });
        }, duration);
    }

    window.showNotification = showNotification;
})();
