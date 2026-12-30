// Every call to the backend goes through this file.
const API_URL = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");
const SESSION_KEY = "session"; // { token, user }

export function loadSession() {
  try {
    return JSON.parse(localStorage.getItem(SESSION_KEY));
  } catch {
    return null;
  }
}

export function saveSession(session) {
  if (session) localStorage.setItem(SESSION_KEY, JSON.stringify(session));
  else localStorage.removeItem(SESSION_KEY);
}

async function request(path, { method = "GET", json, form, auth = false } = {}) {
  const headers = {};
  if (json) headers["Content-Type"] = "application/json";
  if (auth) headers.Authorization = `Bearer ${loadSession()?.token ?? ""}`;

  let response;
  try {
    response = await fetch(API_URL + path, {
      method,
      headers,
      body: json ? JSON.stringify(json) : form,
    });
  } catch {
    throw new Error("Cannot reach the server. Is the backend running?");
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    // The token expired or is invalid: AuthProvider listens for this and logs out.
    if (auth && response.status === 401) window.dispatchEvent(new Event("session-expired"));
    const error = new Error(data?.message || "Cannot reach the server. Is the backend running?");
    error.fields = data?.errors || {};
    throw error;
  }
  return data;
}

export const register = (values) =>
  request("/api/auth/register", { method: "POST", json: values });
export const login = (values) =>
  request("/api/auth/login", { method: "POST", json: values });

export const getPackages = (cityName) =>
  request("/api/packages" + (cityName ? `?city_name=${encodeURIComponent(cityName)}` : ""));
export const createPackage = (form) =>
  request("/api/packages", { method: "POST", form, auth: true });
export const updatePackage = (id, form) =>
  request(`/api/packages/${id}`, { method: "PUT", form, auth: true });
export const deletePackage = (id) =>
  request(`/api/packages/${id}`, { method: "DELETE", auth: true });

export const imageUrl = (path) => (path.startsWith("/") ? API_URL + path : path);
