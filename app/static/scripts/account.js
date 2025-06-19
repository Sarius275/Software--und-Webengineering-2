document.addEventListener("DOMContentLoaded", function () {
    console.log("Account.js DOM loaded"); // Debug log

    // Ensure modal is hidden initially
    const modal = document.getElementById("profile-image-selector");
    if (modal) {
        modal.style.display = "none";
        console.log("Modal initially hidden");
    }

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

    // Debug logging
    console.log("Change avatar button:", changeAvatarBtn);
    console.log("Profile selector modal:", profileSelector);
    console.log("Close selector button:", closeSelectorBtn);
    console.log("Image options count:", imageOptions.length);

    // --- Modal Logic ---
    function showModal() {
        console.log("Showing modal"); // Debug log
        if (profileSelector) {
            // Add CSS class
            profileSelector.classList.add("is-visible");

            // Also ensure visibility with direct styles as fallback
            profileSelector.style.display = "flex";
            profileSelector.style.position = "fixed";
            profileSelector.style.top = "0";
            profileSelector.style.left = "0";
            profileSelector.style.width = "100%";
            profileSelector.style.height = "100%";
            profileSelector.style.backgroundColor = "rgba(0, 0, 0, 0.5)";
            profileSelector.style.zIndex = "1000";
            profileSelector.style.justifyContent = "center";
            profileSelector.style.alignItems = "center";

            document.body.classList.add("modal-open");
            document.body.style.overflow = "hidden";
            updateSelectedState();
            console.log("Modal shown successfully");
        } else {
            console.error("Profile selector not found");
        }
    }

    function hideModal() {
        console.log("Hiding modal"); // Debug log
        if (profileSelector) {
            profileSelector.classList.remove("is-visible");
            profileSelector.style.display = "none";
            document.body.classList.remove("modal-open");
            document.body.style.overflow = "";
            console.log("Modal hidden successfully");
        }
    }

    // Enhanced button attachment with multiple approaches
    function attachChangeAvatarListener() {
        const btn = document.getElementById("change-avatar-btn");
        const profileImg = document.getElementById("current-profile-img");
        console.log("Attempting to attach listener to:", btn, profileImg);

        if (btn) {
            console.log("Adding click listener to change avatar button");
            // Remove any existing listeners first
            btn.removeEventListener("click", handleChangeAvatarClick);
            btn.addEventListener("click", handleChangeAvatarClick);
            console.log("Event listener attached successfully");
        } else {
            console.error("Change avatar button not found");
        }

        if (profileImg) {
            console.log("Adding click listener to profile image");
            // Remove any existing listeners first
            profileImg.removeEventListener("click", handleChangeAvatarClick);
            profileImg.addEventListener("click", handleChangeAvatarClick);
            console.log("Profile image event listener attached successfully");
            return true;
        } else {
            console.error("Profile image not found");
            return false;
        }
    }

    function handleChangeAvatarClick(e) {
        console.log("Change avatar button clicked!", e);
        e.preventDefault();
        e.stopPropagation();
        showModal();
    }

    // Try to attach the listener
    if (!attachChangeAvatarListener()) {
        // Fallback: try again after a short delay
        setTimeout(() => {
            console.log("Retrying button attachment...");
            attachChangeAvatarListener();
        }, 100);
    }

    // Additional fallback: use event delegation
    document.addEventListener("click", function (e) {
        if (
            e.target &&
            (e.target.id === "change-avatar-btn" || e.target.id === "current-profile-img")
        ) {
            console.log("Change avatar/profile image clicked via delegation");
            e.preventDefault();
            showModal();
        }
    });

    if (closeSelectorBtn) {
        closeSelectorBtn.addEventListener("click", function (e) {
            console.log("Close selector button clicked");
            e.preventDefault();
            hideModal();
        });
    } else {
        console.error("Close selector button not found");
    }

    // Close modal if clicking outside of the content
    if (profileSelector) {
        profileSelector.addEventListener("click", function (event) {
            if (event.target === profileSelector) {
                hideModal();
            }
        });
    }

    // --- Avatar / Profile Picture Logic ---
    function getCurrentImageName() {
        if (!currentProfileImg) return null;
        const src = currentProfileImg.src;
        return src.substring(src.lastIndexOf("/") + 1);
    }

    function updateSelectedState() {
        const currentImage = getCurrentImageName();
        console.log("Current image:", currentImage); // Debug log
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
            console.log("Image option clicked:", option.getAttribute("data-image"));
            const selectedImage = option.getAttribute("data-image");
            const newImageSrc = option.querySelector(".profile-image-option__img").src;

            // Update both avatar images on the page
            if (currentProfileImg) {
                currentProfileImg.src = newImageSrc;
            }
            if (sidebarAvatar) {
                sidebarAvatar.src = newImageSrc;
            }

            updateSelectedState();
            hideModal();
            updateProfilePicture(selectedImage);
        });
    });

    function updateProfilePicture(profilePicture) {
        console.log("Updating profile picture to:", profilePicture);

        // Check if offline
        if (!navigator.onLine) {
            if (typeof window.showNotification === "function") {
                window.showNotification(
                    "You're offline. Please try again when connected.",
                    "warning"
                );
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
            .then((response) => {
                console.log("Profile picture update response:", response);
                if (!response.ok) {
                    return response.json().then((data) => {
                        throw new Error(data.error || "Update failed");
                    });
                }
                return response.json();
            })
            .then((data) => {
                console.log("Profile picture updated successfully:", data);
                const headerAvatar = document.querySelector(".header__auth .header-profile-img");
                if (headerAvatar) {
                    headerAvatar.src = `/static/images/${profilePicture}`;
                }

                // Show success notification
                if (typeof window.showNotification === "function") {
                    window.showNotification("Profile picture updated successfully!", "success");
                }
            })
            .catch((error) => {
                console.error("Failed to update profile picture:", error);
                const errorMessage = "Failed to update profile picture: " + error.message;
                if (typeof window.showNotification === "function") {
                    window.showNotification(errorMessage, "error");
                } else {
                    alert(errorMessage);
                }

                // Revert the image changes on error
                if (currentProfileImg && sidebarAvatar) {
                    const originalImage = getCurrentImageName();
                    // You might want to store the original image somewhere to revert
                }
            });
    }

    // --- Password Update Logic ---
    function showPasswordError(message) {
        if (passwordSuccess) passwordSuccess.style.display = "none";
        if (passwordError) {
            passwordError.textContent = message;
            passwordError.style.display = "block";
        }
    }

    function showPasswordSuccess(message) {
        if (passwordError) passwordError.style.display = "none";
        if (passwordSuccess) {
            passwordSuccess.textContent = message;
            passwordSuccess.style.display = "block";
        }

        // // Auto-logout after password change for security
        // setTimeout(() => {
        //     passwordSuccess.textContent = message + " Redirecting to login...";
        // }, 1500);

        // setTimeout(() => {
        //     window.location.href = "/login?message=Password updated successfully. Please sign in with your new password.";
        // }, 3000);
    }

    function clearPasswordFields() {
        if (currentPasswordInput) currentPasswordInput.value = "";
        if (newPasswordInput) newPasswordInput.value = "";
        if (confirmPasswordInput) confirmPasswordInput.value = "";
        if (passwordError) passwordError.style.display = "none";
    }

    if (savePasswordBtn) {
        savePasswordBtn.addEventListener("click", function () {
            const currentPassword = currentPasswordInput ? currentPasswordInput.value : "";
            const newPassword = newPasswordInput ? newPasswordInput.value : "";
            const confirmPassword = confirmPasswordInput ? confirmPasswordInput.value : "";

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
    }

    if (cancelPasswordBtn) {
        cancelPasswordBtn.addEventListener("click", clearPasswordFields);
    }

    function updatePassword(currentPassword, newPassword) {
        fetch("/profile/update-password", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword,
            }),
        })
            .then((response) => {
                if (!response.ok) {
                    return response.json().then((data) => {
                        throw new Error(data.error || "Update failed");
                    });
                }
                return response.json();
            })
            .then((data) => {
                clearPasswordFields();
                showPasswordSuccess("Password updated successfully!");
            })
            .catch((error) => {
                showPasswordError(error.message);
            });
    }

    // --- Sidebar Navigation ---
    const sidebarLinks = document.querySelectorAll(".account-sidebar__link");

    sidebarLinks.forEach((link) => {
        link.addEventListener("click", function (e) {
            e.preventDefault();

            sidebarLinks.forEach((l) => l.classList.remove("account-sidebar__link--active"));
            this.classList.add("account-sidebar__link--active");

            const targetId = this.getAttribute("href").substring(1);
            const targetElement = document.getElementById(targetId);

            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 80, // Adjust for sticky header
                    behavior: "smooth",
                });
            }
        });
    });

    // --- Initial State ---
    updateSelectedState();
    console.log("Account.js initialization complete");

    // Global functions for debugging
    window.testProfileModal = function () {
        console.log("Testing profile modal...");
        const btn = document.getElementById("change-avatar-btn");
        const modal = document.getElementById("profile-image-selector");
        console.log("Button:", btn);
        console.log("Modal:", modal);
        if (modal) {
            showModal();
        } else {
            console.error("Modal not found!");
        }
    };

    window.debugProfileElements = function () {
        console.log("=== Profile Elements Debug ===");
        console.log("Change button:", document.getElementById("change-avatar-btn"));
        console.log("Modal:", document.getElementById("profile-image-selector"));
        console.log("Close button:", document.getElementById("close-selector-btn"));
        console.log("Image options:", document.querySelectorAll(".profile-image-option").length);
        console.log("Current profile img:", document.getElementById("current-profile-img"));
    };
});
