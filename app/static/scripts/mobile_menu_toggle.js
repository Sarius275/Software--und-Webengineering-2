document.addEventListener("DOMContentLoaded", function () {
    const menuToggle = document.querySelector(".header__menu-toggle");
    const nav = document.querySelector(".header__nav");
    const body = document.body;

    if (menuToggle && nav) {
        menuToggle.addEventListener("click", function (e) {
            e.preventDefault();
            e.stopPropagation();
            
            const isOpen = nav.classList.contains("is-open");
            
            if (isOpen) {
                // Close menu
                menuToggle.classList.remove("is-active");
                nav.classList.remove("is-open");
                body.classList.remove("nav-open");
            } else {
                // Open menu
                menuToggle.classList.add("is-active");
                nav.classList.add("is-open");
                body.classList.add("nav-open");
            }
        });

        // Close menu when clicking on the overlay (but not on nav content)
        nav.addEventListener("click", function (e) {
            if (e.target === nav) {
                menuToggle.classList.remove("is-active");
                nav.classList.remove("is-open");
                body.classList.remove("nav-open");
            }
        });

        // Close menu when pressing Escape key
        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && nav.classList.contains("is-open")) {
                menuToggle.classList.remove("is-active");
                nav.classList.remove("is-open");
                body.classList.remove("nav-open");
            }
        });
    }
});