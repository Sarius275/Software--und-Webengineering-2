document.addEventListener("DOMContentLoaded", function () {
    const editButton = document.getElementById("edit-profile-btn");
    const saveButton = document.getElementById("save-profile-btn");
    const passwordFields = document.querySelector(".password-fields");
    const passwordError = document.getElementById("password-error");

    document.getElementById("edit-profile-btn").addEventListener("click", function () {
        document.getElementById("edit-profile-btn").style.display = "none";
        document.getElementById("save-profile-btn").style.display = "inline-block";

        document.getElementById("email-display").style.display = "none";
        document.getElementById("email-input").style.display = "block";

        document.getElementById("password-display").style.display = "none";
        passwordFields.style.display = "block";
    });

    document.getElementById("save-profile-btn").addEventListener("click", function () {
        const newEmail = document.getElementById("email-input").value;
        const currentPassword = document.getElementById("current-password-input").value;
        const newPassword = document.getElementById("new-password-input").value;
        const confirmPassword = document.getElementById("confirm-password-input").value;

        if (newPassword || currentPassword || confirmPassword) {
            if (!currentPassword) {
                showPasswordError("Current password is required");
                return;
            }
            
            if (newPassword !== confirmPassword) {
                showPasswordError("New passwords do not match");
                return;
            }
            
            if (newPassword.length < 8) {
                showPasswordError("Password must be at least 8 characters");
                return;
            }
            updatePassword(currentPassword, newPassword);
        }


        document.getElementById("edit-profile-btn").style.display = "inline-block";
        document.getElementById("save-profile-btn").style.display = "none";

        document.getElementById("email-display").style.display = "block";
        document.getElementById("email-input").style.display = "none";

        document.getElementById("password-display").style.display = "block";
        passwordFields.style.display = "none";
        
        document.getElementById("current-password-input").value = "";
        document.getElementById("new-password-input").value = "";
        document.getElementById("confirm-password-input").value = "";
        passwordError.style.display = "none";
    });

    function showPasswordError(message) {
        passwordError.textContent = message;
        passwordError.style.display = "block";
    }

    function updatePassword(currentPassword, newPassword) {
        fetch('/profile/update-password', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword
            })
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(data => {
                    throw new Error(data.error || 'Failed to update password');
                });
            }
            return response.json();
        })
        .then(data => {
            alert('Password updated successfully');
        })
        .catch(error => {
            showPasswordError(error.message);
        });
    }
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
            
            // TODO: Implement profile image update
        });
    });
    
    // Future function for profile image update
    // function updateProfileImage(imageName) {
});