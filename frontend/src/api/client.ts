import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
});

function readCookie(name: string): string | null {
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
  return match ? decodeURIComponent(match[1]) : null;
}

const UNSAFE_METHODS = new Set(["post", "put", "patch", "delete"]);

apiClient.interceptors.request.use((config) => {
  const method = config.method?.toLowerCase();
  if (method && UNSAFE_METHODS.has(method)) {
    const csrfToken = readCookie("csrftoken");
    if (csrfToken) {
      config.headers["X-CSRFToken"] = csrfToken;
    }
  }
  return config;
});

export const SESSION_EXPIRED_EVENT = "api:session-expired";

// A 401 mid-session means the cookie expired or was revoked server-side —
// without this, pages just keep showing stale data and every subsequent
// action silently 401s (ISO 25010 reliability: fault tolerance). Login
// itself intentionally returns 401 on bad credentials, so we don't want to
// force a redirect from that specific request.
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const url = error.config?.url ?? "";
    // Both are expected-401 checks (bad login credentials, or the
    // "am I logged in yet" probe on app boot) rather than a session that
    // expired mid-use — neither should force a logout/redirect.
    const isExpectedAuthCheck = url.includes("/auth/login/") || url.endsWith("/auth/me/");
    if (error.response?.status === 401 && !isExpectedAuthCheck) {
      window.dispatchEvent(new CustomEvent(SESSION_EXPIRED_EVENT));
    }
    return Promise.reject(error);
  }
);
