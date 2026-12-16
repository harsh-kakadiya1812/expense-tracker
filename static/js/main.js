// main.js — progressive enhancement for Tracko UI
document.addEventListener("DOMContentLoaded", () => {
    const deleteForms = document.querySelectorAll("form[data-confirm-delete]");
    deleteForms.forEach((form) => {
        form.addEventListener("submit", (event) => {
            const label = form.getAttribute("data-confirm-delete") || "this expense";
            if (!window.confirm(`Delete "${label}"? This cannot be undone.`)) {
                event.preventDefault();
            }
        });
    });
});
