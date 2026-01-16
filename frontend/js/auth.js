// auth.js - Authentication logic
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("loginForm");
  const errorDiv = document.getElementById("error");

  if (!form) {
    console.error("loginForm not found in HTML");
    return;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    // Get form elements
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const submitBtn = form.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoader = submitBtn.querySelector('.btn-loader');

    const email = emailInput.value.trim();
    const password = passwordInput.value;

    // Clear previous errors
    errorDiv.textContent = "";
    errorDiv.style.display = "none";

    // Show loading state
    submitBtn.disabled = true;
    btnText.style.display = "none";
    btnLoader.style.display = "inline";

    try {
      const res = await fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.message || data.msg || "Email ou mot de passe incorrect");
      }

      // Store tokens and user info
      localStorage.setItem("access_token", data.access_token);
      if (data.refresh_token) {
        localStorage.setItem("refresh_token", data.refresh_token);
      }
      localStorage.setItem("user_email", data.email);
      localStorage.setItem("user_role", data.role);

      // Redirect to dashboard
      window.location.href = "dashboard.html";

    } catch (error) {
      console.error("Login error:", error);
      errorDiv.textContent = error.message || "Une erreur s'est produite lors de la connexion";
      errorDiv.style.display = "block";

      // Reset button state
      submitBtn.disabled = false;
      btnText.style.display = "inline";
      btnLoader.style.display = "none";
    }
  });

  // Handle register link (if you want to add registration later)
  const registerLink = document.getElementById("registerLink");
  if (registerLink) {
    registerLink.addEventListener("click", (e) => {
      e.preventDefault();
      alert("La fonctionnalité d'inscription sera bientôt disponible !");
    });
  }
});

// Logout function (can be called from dashboard)
function logout() {
  const token = localStorage.getItem("access_token");
  
  if (token) {
    // Call logout endpoint
    fetch(`${API_URL}/auth/logout`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      }
    }).catch(err => console.error("Logout error:", err));
  }

  // Clear local storage
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  localStorage.removeItem("user_email");
  localStorage.removeItem("user_role");

  // Redirect to login
  window.location.href = "index.html";
}

// Check if user is already logged in (for login page)
if (window.location.pathname.includes("index.html") || window.location.pathname === "/") {
  const token = localStorage.getItem("access_token");
  if (token) {
    // User is already logged in, redirect to dashboard
    window.location.href = "dashboard.html";
  }
}
