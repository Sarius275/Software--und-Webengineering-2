document.addEventListener("DOMContentLoaded", function () {
    const menuToggle = document.querySelector(".header__menu-toggle");
    const nav = document.querySelector(".header__nav");
    const body = document.body;

    if (menuToggle && nav) {
        menuToggle.addEventListener("click", function (event) {
            event.preventDefault();
            event.stopPropagation();

            const isOpen = nav.classList.contains("is-open");

            if (isOpen) {
                menuToggle.classList.remove("is-active");
                nav.classList.remove("is-open");
                body.classList.remove("nav-open");
            } else {
                menuToggle.classList.add("is-active");
                nav.classList.add("is-open");
                body.classList.add("nav-open");
            }
        });

        nav.addEventListener("click", function (event) {
            if (event.target === nav) {
                menuToggle.classList.remove("is-active");
                nav.classList.remove("is-open");
                body.classList.remove("nav-open");
            }
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape" && nav.classList.contains("is-open")) {
                menuToggle.classList.remove("is-active");
                nav.classList.remove("is-open");
                body.classList.remove("nav-open");
            }
        });
    }
});
