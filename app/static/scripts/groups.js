document.addEventListener("DOMContentLoaded", () => {
    if (!window.USER_GROUPS_PAGE) return;

    const inviteModal = document.getElementById("invite-link-modal");
    const inviteInput = document.getElementById("invite-link-input");
    const copyInviteBtn = document.getElementById("copy-invite-link-btn");
    const closeInviteBtn = document.getElementById("close-invite-modal");

    function showInviteModal(link) {
        if (!inviteModal) return;
        inviteInput.value = link;
        inviteModal.classList.add("is-visible");
        document.body.classList.add("modal-open");
        inviteInput.select();
    }

    function hideInviteModal() {
        if (!inviteModal) return;
        inviteModal.classList.remove("is-visible");
        document.body.classList.remove("modal-open");
    }

    if (closeInviteBtn) {
        closeInviteBtn.addEventListener("click", hideInviteModal);
    }

    if (inviteModal) {
        inviteModal.addEventListener("click", (event) => {
            if (event.target === inviteModal) {
                hideInviteModal();
            }
        });
    }

    if (copyInviteBtn) {
        copyInviteBtn.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(inviteInput.value);
                if (typeof window.showNotification === "function") {
                    window.showNotification("Invite link copied to clipboard", "success");
                } else {
                    alert("Invite link copied: " + inviteInput.value);
                }
            } catch (error) {
                console.error(error);
                if (typeof window.showNotification === "function") {
                    window.showNotification("Failed to copy invite link", "error");
                } else {
                    alert("Failed to copy invite link");
                }
            }
        });
    }

    const buttons = document.querySelectorAll(".create-invite-btn");
    buttons.forEach((btn) => {
        btn.addEventListener("click", async () => {
            const groupId = btn.dataset.groupId;
            if (!groupId) return;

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

            try {
                const response = await fetch(`/groups/${groupId}/invite-token`, {
                    method: "POST",
                    credentials: "same-origin",
                });

                if (!response.ok) {
                    throw new Error("Failed to create invite link");
                }

                const data = await response.json();
                const link = data.invite_link;

                await navigator.clipboard.writeText(link);
                showInviteModal(link);

                if (typeof window.showNotification === "function") {
                    window.showNotification("Invite link copied to clipboard", "success");
                }
            } catch (error) {
                console.error(error);
                if (typeof window.showNotification === "function") {
                    window.showNotification("Error generating invite link", "error");
                } else {
                    alert("Error generating invite link");
                }
            }
        });
    });

    const leaveButtons = document.querySelectorAll(".leave-group-btn");
    leaveButtons.forEach((btn) => {
        btn.addEventListener("click", async () => {
            const groupId = btn.dataset.groupId;
            if (!groupId) return;

            const confirmed = confirm(
                "Are you sure you want to leave this group? If you are the creator, the group will be deleted."
            );
            if (!confirmed) return;

            try {
                const response = await fetch(`/groups/${groupId}/leave`, {
                    method: "POST",
                    credentials: "same-origin",
                });

                if (!response.ok) {
                    throw new Error("Failed to leave group");
                }

                if (typeof window.showNotification === "function") {
                    window.showNotification("You have left the group", "success");
                }

                const card = btn.closest(".group-card");
                if (card) {
                    card.remove();
                }

                if (document.querySelectorAll(".group-card.group-card--slim").length === 0) {
                    window.location.reload();
                }
            } catch (error) {
                console.error(error);
                if (typeof window.showNotification === "function") {
                    window.showNotification("Error leaving group", "error");
                } else {
                    alert("Error leaving group");
                }
            }
        });
    });
});
