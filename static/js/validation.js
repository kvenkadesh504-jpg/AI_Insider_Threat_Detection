document.addEventListener("DOMContentLoaded", function () {
  const passwordField = document.querySelector('input[name="password"]');
  const confirmField = document.querySelector('input[name="confirm_password"]');

  if (passwordField && confirmField) {
    const form = passwordField.closest("form");
    form.addEventListener("submit", function (e) {
      if (passwordField.value !== confirmField.value) {
        e.preventDefault();
        alert("Passwords do not match.");
        return;
      }
      const strong = /(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,}/.test(passwordField.value);
      if (!strong) {
        e.preventDefault();
        alert("Password must be 8+ characters and include upper, lower, digit and symbol.");
      }
    });
  }
});
