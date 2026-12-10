const AUTH_API = "http://localhost:5000/api";

function saveSession(token, user) {
  localStorage.setItem("orbit_token", token);
  localStorage.setItem("orbit_user", JSON.stringify(user));
}

function clearSession() {
  localStorage.removeItem("orbit_token");
  localStorage.removeItem("orbit_user");
}

function getToken() {
  return localStorage.getItem("orbit_token");
}

function getUser() {
  try {
    return JSON.parse(localStorage.getItem("orbit_user") || "null");
  } catch {
    return null;
  }
}

// If someone who's already logged in lands on login/register, skip straight in.
if (getToken() && (location.pathname.endsWith("login.html") || location.pathname.endsWith("register.html"))) {
  window.location.href = "index.html";
}

async function authApi(path, options = {}) {
  const { headers, ...rest } = options;
  const res = await fetch(`${AUTH_API}${path}`, {
    ...rest,
    headers: { "Content-Type": "application/json", ...headers },
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(body.message || body.error || `Request failed (${res.status})`);
  }
  return body;
}

function authGuard(fn) {
  return async (...args) => {
    const errEl = document.getElementById("auth-error");
    if (errEl) errEl.textContent = "";
    try {
      await fn(...args);
    } catch (err) {
      if (errEl) errEl.textContent = err.message || "Something went wrong";
    }
  };
}