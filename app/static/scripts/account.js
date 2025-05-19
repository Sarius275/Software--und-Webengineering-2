document.addEventListener("DOMContentLoaded", function () {
  const editButton = document.getElementById("edit-profile-btn");
  const saveButton = document.getElementById("save-profile-btn");
  const passwordFields = document.querySelector(".password-fields");
  const passwordError = document.getElementById("password-error");

  // Toggle edit mode
  editButton.addEventListener("click", function () {
    // Hide edit button, show save button
    editButton.style.display = "none";
    saveButton.style.display = "inline-flex";

    document.getElementById("email-display").style.display = "none";
    document.getElementById("email-input").style.display = "block";

    document.getElementById("password-display").style.display = "none";
    passwordFields.style.display = "block";
  });

  saveButton.addEventListener("click", function () {
    const newEmail = document.getElementById("email-input").value;
    const currentPassword = document.getElementById(
      "current-password-input"
    ).value;
    const newPassword = document.getElementById("new-password-input").value;
    const confirmPassword = document.getElementById(
      "confirm-password-input"
    ).value;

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

    // Return to display mode
    editButton.style.display = "inline-flex";
    saveButton.style.display = "none";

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
    fetch("/profile/update-password", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        current_password: currentPassword,
        new_password: newPassword,
      }),
    })
      .then((response) => {
        if (!response.ok) {
          return response.json().then((data) => {
            throw new Error(data.error || "Failed to update password");
          });
        }
        return response.json();
      })
      .then((data) => {
        const successMessage = document.createElement("div");
        successMessage.className = "password-success";
        successMessage.textContent = "Password updated successfully";
        passwordError.parentNode.insertBefore(successMessage, passwordError);

        setTimeout(() => {
          successMessage.remove();
        }, 3000);
      })
      .catch((error) => {
        showPasswordError(error.message);
      });
  }
});

// Profile image selection
document.addEventListener("DOMContentLoaded", function () {
  const profileImg = document.getElementById("current-profile-img");
  const imageSelection = document.getElementById("profile-image-selection");
  const imageOptions = document.querySelectorAll(".profile-image-option");

  profileImg.addEventListener("click", function () {
    imageSelection.style.display = "block";
  });

  // Handle image selection
  imageOptions.forEach((option) => {
    option.addEventListener("click", function () {
      const selectedImage = option.getAttribute("data-image");
      profileImg.src = `/static/images/${selectedImage}.jpg`;
      imageSelection.style.display = "none";

      // TODO: Implement profile image update
    });
  });

  document.addEventListener("click", function (event) {
    if (event.target !== profileImg && !imageSelection.contains(event.target)) {
      imageSelection.style.display = "none";
    }
  });
});
