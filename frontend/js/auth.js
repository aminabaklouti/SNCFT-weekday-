document.addEventListener("DOMContentLoaded", () => {
  // If already logged in, redirect away from auth pages
  const token = localStorage.getItem("access_token");
  const isAuthPage =
    window.location.pathname.endsWith("/index.html") ||
    window.location.pathname.endsWith("/register.html") ||
    window.location.pathname === "/" ||
    window.location.pathname.endsWith("/");

  if (token && isAuthPage) {
    window.location.href = "dashboard.html";
    return;
  }

  // Shared helpers
  function setError(errorDiv, msg) {
    if (!errorDiv) return;
    errorDiv.textContent = msg || "";
    errorDiv.style.display = msg ? "block" : "none";
  }

  function setLoading(form, loading) {
    if (!form) return;
    const submitBtn = form.querySelector('button[type="submit"]');
    if (!submitBtn) return;
    const btnText = submitBtn.querySelector(".btn-text");
    const btnLoader = submitBtn.querySelector(".btn-loader");

    submitBtn.disabled = loading;
    if (btnText) btnText.style.display = loading ? "none" : "inline";
    if (btnLoader) btnLoader.style.display = loading ? "inline" : "none";
  }

  // ============ LOGIN ============
  const loginForm = document.getElementById("loginForm");
  if (loginForm) {
    const errorDiv = document.getElementById("error");

    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const email = (document.getElementById("email")?.value || "").trim();
      const password = document.getElementById("password")?.value || "";

      setError(errorDiv, "");
      setLoading(loginForm, true);

      try {
        const res = await fetch(`${API_URL}/auth/login`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, password })
        });

        const data = await res.json().catch(() => ({}));

        if (!res.ok) {
          throw new Error(data.message || data.msg || "Email or password is incorrect");
        }

        localStorage.setItem("access_token", data.access_token);
        if (data.refresh_token) localStorage.setItem("refresh_token", data.refresh_token);
        localStorage.setItem("user_email", data.email || email);
        localStorage.setItem("user_role", data.role || "passenger");

        window.location.href = "dashboard.html";
      } catch (err) {
        console.error("Login error:", err);
        setError(errorDiv, err.message || "An error occurred during login");
        setLoading(loginForm, false);
      }
    });
  }

  // ============ REGISTER ============
  const registerForm = document.getElementById("registerForm");
  if (registerForm) {
    const errorDiv = document.getElementById("error");

    registerForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const email = (document.getElementById("email")?.value || "").trim();
      const password = document.getElementById("password")?.value || "";
      const confirmPassword = document.getElementById("confirm_password")?.value || "";

      setError(errorDiv, "");

      if (password !== confirmPassword) {
        setError(errorDiv, "Passwords do not match");
        return;
      }
      if (password.length < 6) {
        setError(errorDiv, "Password must be at least 6 characters");
        return;
      }

      setLoading(registerForm, true);

      try {
        const res = await fetch(`${API_URL}/auth/register`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, password, role: "passenger" })
        });

        const data = await res.json().catch(() => ({}));

        if (!res.ok) {
          throw new Error(data.message || data.msg || "Registration failed");
        }

        alert("✅ Account created successfully! Please log in.");
        window.location.href = "index.html";
      } catch (err) {
        console.error("Register error:", err);
        setError(errorDiv, err.message || "An error occurred during registration");
        setLoading(registerForm, false);
      }
    });
  }
});

// Logout function used from dashboard
function logout() {
  const token = localStorage.getItem("access_token");

  if (token) {
    fetch(`${API_URL}/auth/logout`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}` }
    }).catch(err => console.error("Logout error:", err));
  }

  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  localStorage.removeItem("user_email");
  localStorage.removeItem("user_role");

  window.location.href = "index.html";
}
