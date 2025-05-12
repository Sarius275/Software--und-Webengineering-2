document.addEventListener("DOMContentLoaded", function () {
    const editButton = document.getElementById("edit-profile-btn");
    const saveButton = document.getElementById("save-profile-btn");

    document.getElementById("edit-profile-btn").addEventListener("click", function () {
        document.getElementById("edit-profile-btn").style.display = "none";
        document.getElementById("save-profile-btn").style.display = "inline-block";

        document.getElementById("email-display").style.display = "none";
        document.getElementById("email-input").style.display = "block";

        document.getElementById("password-display").style.display = "none";
        document.getElementById("password-input").style.display = "block";
    });

    document.getElementById("save-profile-btn").addEventListener("click", function () {
        const newEmail = document.getElementById("email-input").value;
        const newPassword = document.getElementById("password-input").value;

        document.getElementById("email-display").textContent = newEmail;
        document.getElementById("password-display").textContent = "••••••••••••••••••";

        document.getElementById("edit-profile-btn").style.display = "inline-block";
        document.getElementById("save-profile-btn").style.display = "none";

        document.getElementById("email-display").style.display = "block";
        document.getElementById("email-input").style.display = "none";

        document.getElementById("password-display").style.display = "block";
        document.getElementById("password-input").style.display = "none";
    });
});

document.addEventListener("DOMContentLoaded", function () {
    const profileImg = document.getElementById("current-profile-img");
    const imageSelection = document.getElementById("profile-image-selection");
    const imageOptions = document.querySelectorAll(".profile-image-option");


    profileImg.addEventListener("click", function () {
        imageSelection.style.display = "block";
    });


    imageOptions.forEach(option => {
        option.addEventListener("click", function () {
            const selectedImage = option.getAttribute("data-image");
            profileImg.src = `/static/images/${selectedImage}.jpg`;
            imageSelection.style.display = "none";
        });
    });
});