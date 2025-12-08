// frontend/src/assets/js/auth.js
/*
  Handles Login and Registration logic.
  - Toggles between Login and Register modes.
  - Sends requests to /auth/login or /auth/register.
  - Stores JWT token in localStorage on success.
  - Redirects to dashboard (/) after login.
*/

const form = document.getElementById('auth-form');
const pageTitle = document.getElementById('page-title');
const submitBtn = document.getElementById('submit-btn');
const switchLink = document.getElementById('switch-link');
const switchText = document.getElementById('switch-text');
const emailGroup = document.getElementById('email-group');
const errorBox = document.getElementById('error-box');

let isLogin = true;

// Toggle between Login and Register
switchLink.addEventListener('click', (e) => {
    e.preventDefault();
    isLogin = !isLogin;
    if (isLogin) {
        pageTitle.textContent = 'Login';
        submitBtn.textContent = 'Sign In';
        switchText.textContent = 'New here?';
        switchLink.textContent = 'Create an account';
        emailGroup.style.display = 'none';
        document.getElementById('email').required = false;
    } else {
        pageTitle.textContent = 'Register';
        submitBtn.textContent = 'Sign Up';
        switchText.textContent = 'Already have an account?';
        switchLink.textContent = 'Sign In';
        emailGroup.style.display = 'block';
        document.getElementById('email').required = true;
    }
    errorBox.style.display = 'none';
});

// Handle Form Submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const email = document.getElementById('email').value;

    const baseUrl = window.location.origin;
    const endpoint = isLogin ? `${baseUrl}/auth/login` : `${baseUrl}/auth/register`;
    const payload = isLogin
        ? { username, password }
        : { username, email, password };

    try {
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.msg || 'An error occurred');
        }

        if (isLogin) {
            // Store token and redirect
            localStorage.setItem('token', data.access_token);
            localStorage.setItem('role', data.role);
            window.location.href = '/dashboard';
        } else {
            // Registration successful, switch to login
            alert('Registration successful! Please sign in.');
            switchLink.click();
        }
    } catch (err) {
        console.error('Auth Error:', err);
        errorBox.textContent = err.message || 'Network error. Check console.';
        errorBox.style.display = 'block';
    }
});
