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

// Un 401 a mitad de sesión significa que la cookie expiró o fue revocada del
// lado del servidor — sin esto, las páginas siguen mostrando datos viejos y
// cada acción posterior falla en silencio con 401 (fiabilidad ISO 25010:
// tolerancia a fallos). El login mismo devuelve 401 a propósito con
// credenciales incorrectas, así que no queremos forzar un redirect desde esa
// solicitud en particular.
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const url = error.config?.url ?? "";
    // Ambos son chequeos de 401 esperado (credenciales de login incorrectas,
    // o el sondeo "¿ya estoy logueado?" al arrancar la app) y no una sesión
    // que expiró en uso — ninguno debe forzar un logout/redirect.
    const isExpectedAuthCheck = url.includes("/auth/login/") || url.endsWith("/auth/me/");
    if (error.response?.status === 401 && !isExpectedAuthCheck) {
      window.dispatchEvent(new CustomEvent(SESSION_EXPIRED_EVENT));
    }
    return Promise.reject(error);
  }
);
