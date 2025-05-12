document.addEventListener("DOMContentLoaded", function () {
    const menuToggle = document.querySelector(".header__menu-toggle");
    const nav = document.querySelector(".header__nav");

    menuToggle.addEventListener("click", function () {
        nav.classList.toggle("is-open");
        const isExpanded =
            menuToggle.getAttribute("aria-expanded") === "true";
        menuToggle.setAttribute("aria-expanded", !isExpanded);
    });
});