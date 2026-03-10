// main.js

// Function to display a welcome message upon page load
function showWelcomeMessage() {
    const welcomeMessage = document.getElementById('welcome-message');
    if (welcomeMessage) {
        welcomeMessage.style.display = 'block';
    }
}

// Event listener for form submission to add validation
document.addEventListener('DOMContentLoaded', function () {
    const forms = document.querySelectorAll('form'); // Select all forms

    forms.forEach(form => {
        form.addEventListener('submit', function (event) {
            const emailInput = form.querySelector('input[type="email"]');
            const passwordInput = form.querySelector('input[type="password"]');

            // Basic validation
            if (emailInput && !emailInput.value) {
                alert("Please enter your email.");
                event.preventDefault(); // Prevent form submission
                return;
            }

            if (passwordInput && !passwordInput.value) {
                alert("Please enter your password.");
                event.preventDefault(); // Prevent form submission
                return;
            }

            // Confirmation before submission
            const isConfirmed = confirm("Do you want to submit the form?");
            if (!isConfirmed) {
                event.preventDefault(); // Prevent form submission
            }
        });
    });

    // Show welcome message on load
    showWelcomeMessage();
});
