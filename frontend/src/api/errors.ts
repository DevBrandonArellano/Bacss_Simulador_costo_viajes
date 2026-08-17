import { isAxiosError } from "axios";

/**
 * Turns a DRF error response into a readable message instead of a generic
 * fallback, so users see *why* an action failed (ISO 25010 usability —
 * user error protection) rather than just that it did.
 *
 * DRF shapes we handle: {"detail": "..."} , {"field": ["msg", ...]},
 * {"non_field_errors": ["msg"]}, or a plain string body.
 */
export function getErrorMessage(error: unknown, fallback: string): string {
  if (!isAxiosError(error)) {
    return fallback;
  }

  if (!error.response) {
    return "No se pudo conectar con el servidor. Verifica tu conexión e intenta de nuevo.";
  }

  const data = error.response.data as unknown;

  if (typeof data === "string" && data.trim()) {
    return data;
  }

  if (data && typeof data === "object") {
    const record = data as Record<string, unknown>;
    const detail = record.detail;
    if (typeof detail === "string") {
      return detail;
    }

    for (const value of Object.values(record)) {
      if (Array.isArray(value) && typeof value[0] === "string") {
        return value[0];
      }
      if (typeof value === "string") {
        return value;
      }
    }
  }

  return fallback;
}
