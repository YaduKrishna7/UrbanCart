document.addEventListener("DOMContentLoaded", () => {

    const menuToggle = document.getElementById("menuToggle");
    const navLinks = document.getElementById("navLinks");

    if (menuToggle && navLinks) {
        menuToggle.setAttribute("aria-expanded", "false");

        menuToggle.addEventListener("click", () => {
            const opened = navLinks.classList.toggle("active");

            menuToggle.textContent = opened ? "×" : "☰";
            menuToggle.setAttribute("aria-expanded", String(opened));
        });
    }

    document.querySelectorAll(".alert-close").forEach(button => {
        button.addEventListener("click", () => {
            button.closest(".alert")?.remove();
        });
    });

    const deleteForm = document.getElementById("deleteAccountForm");

    if (deleteForm) {
        deleteForm.addEventListener("submit", event => {
            if (!confirm("Are you sure you want to delete your account?")) {
                event.preventDefault();
            }
        });
    }

});