document.addEventListener("DOMContentLoaded", function () {
    // --- Elements ---
    const changeAvatarBtn = document.getElementById("change-avatar-btn");
    const profileSelector = document.getElementById("profile-image-selector");
    const closeSelectorBtn = document.getElementById("close-selector-btn");
    const currentProfileImg = document.getElementById("current-profile-img");
    const sidebarAvatar = document.querySelector(".account-sidebar__avatar");
    const imageOptions = document.querySelectorAll(".profile-image-option");

    const savePasswordBtn = document.getElementById("save-password-btn");
    const cancelPasswordBtn = document.getElementById("cancel-password-btn");
    const passwordError = document.getElementById("password-error");
    const passwordSuccess = document.getElementById("password-success");
    const currentPasswordInput = document.getElementById("current-password-input");
    const newPasswordInput = document.getElementById("new-password-input");
    const confirmPasswordInput = document.getElementById("confirm-password-input");

    // --- Modal Logic ---
    function showModal() {
        if (profileSelector) {
            profileSelector.classList.add("is-visible");
            document.body.classList.add("modal-open");
            updateSelectedState();
        }
    }

    function hideModal() {
        if (profileSelector) {
            profileSelector.classList.remove("is-visible");
            document.body.classList.remove("modal-open");
        }
    }

    if (changeAvatarBtn) {
        changeAvatarBtn.addEventListener("click", showModal);
    }
    if (closeSelectorBtn) {
        closeSelectorBtn.addEventListener("click", hideModal);
    }
    // Close modal if clicking outside of the content
    if (profileSelector) {
        profileSelector.addEventListener('click', function (event) {
            if (event.target === profileSelector) {
                hideModal();
            }
        });
    }

    // --- Avatar / Profile Picture Logic ---
    function getCurrentImageName() {
        const src = currentProfileImg.src;
        return src.substring(src.lastIndexOf('/') + 1);
    }

    function updateSelectedState() {
        const currentImage = getCurrentImageName();
        imageOptions.forEach((option) => {
            if (option.getAttribute("data-image") === currentImage) {
                option.classList.add("profile-image-option--selected");
            } else {
                option.classList.remove("profile-image-option--selected");
            }
        });
    }

    imageOptions.forEach((option) => {
        option.addEventListener("click", function () {
            const selectedImage = option.getAttribute("data-image");
            const newImageSrc = option.querySelector(".profile-image-option__img").src;

            // Update both avatar images on the page
            currentProfileImg.src = newImageSrc;
            if (sidebarAvatar) {
                sidebarAvatar.src = newImageSrc;
            }

            updateSelectedState();
            hideModal();
            updateProfilePicture(selectedImage);
        });
    });

    function updateProfilePicture(profilePicture) {
        // Check if offline
        if (!navigator.onLine) {
            if (typeof window.showNotification === 'function') {
                window.showNotification("You're offline. Please try again when connected.", 'warning');
            } else {
                alert("You're offline. Please try again when connected.");
            }
            return;
        }

        fetch("/profile/update-profile-picture", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ profile_picture: profilePicture }),
        })
            .then(response => {
                if (!response.ok) {
                    return response.json().then(data => { throw new Error(data.error || "Update failed"); });
                }
                return response.json();
            })
            .then(data => {
                console.log("Profile picture updated successfully");
                const headerAvatar = document.querySelector('.header__auth .header-profile-img');
                if (headerAvatar) {
                    headerAvatar.src = `/static/images/${profilePicture}`;
                }
                // Visual feedback is already provided by the image change itself
            })
            .catch(error => {
                console.error("Failed to update profile picture:", error.message);
                const errorMessage = "Failed to update profile picture: " + error.message;
                if (typeof window.showNotification === 'function') {
                    window.showNotification(errorMessage, 'error');
                } else {
                    alert(errorMessage);
                }
            });
    }

    // --- Password Update Logic ---
    function showPasswordError(message) {
        passwordSuccess.style.display = "none";
        passwordError.textContent = message;
        passwordError.style.display = "block";
    }

    function showPasswordSuccess(message) {
        passwordError.style.display = "none";
        passwordSuccess.textContent = message;
        passwordSuccess.style.display = "block";

        // // Auto-logout after password change for security
        // setTimeout(() => {
        //     passwordSuccess.textContent = message + " Redirecting to login...";
        // }, 1500);

        // setTimeout(() => {
        //     window.location.href = "/login?message=Password updated successfully. Please sign in with your new password.";
        // }, 3000);
    }

    function clearPasswordFields() {
        currentPasswordInput.value = "";
        newPasswordInput.value = "";
        confirmPasswordInput.value = "";
        passwordError.style.display = "none";
    }

    savePasswordBtn.addEventListener("click", function () {
        const currentPassword = currentPasswordInput.value;
        const newPassword = newPasswordInput.value;
        const confirmPassword = confirmPasswordInput.value;

        if (!currentPassword) {
            showPasswordError("Current password is required.");
            return;
        }
        if (newPassword.length < 8) {
            showPasswordError("New password must be at least 8 characters long.");
            return;
        }
        if (newPassword !== confirmPassword) {
            showPasswordError("New passwords do not match.");
            return;
        }

        // Proceed with update
        updatePassword(currentPassword, newPassword);
    });

    cancelPasswordBtn.addEventListener("click", clearPasswordFields);

    function updatePassword(currentPassword, newPassword) {
        fetch("/profile/update-password", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword,
            }),
        })
            .then(response => {
                if (!response.ok) {
                    return response.json().then(data => { throw new Error(data.error || 'Update failed'); });
                }
                return response.json();
            })
            .then(data => {
                clearPasswordFields();
                showPasswordSuccess("Password updated successfully!");
            })
            .catch(error => {
                showPasswordError(error.message);
            });
    }

    // --- Sidebar Navigation ---
    const sidebarLinks = document.querySelectorAll('.account-sidebar__link');

    sidebarLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();

            sidebarLinks.forEach(l => l.classList.remove('account-sidebar__link--active'));
            this.classList.add('account-sidebar__link--active');

            const targetId = this.getAttribute('href').substring(1);
            const targetElement = document.getElementById(targetId);

            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 80, // Adjust for sticky header
                    behavior: 'smooth'
                });
            }
        });
    });

    // --- Initial State ---
    updateSelectedState();
});