import { apiClient } from "./client";
import type { LoginPayload, RegisterPayload, User, UserPreferences } from "./types";

export async function fetchCsrfCookie(): Promise<void> {
  await apiClient.get("/auth/csrf/");
}

export async function register(payload: RegisterPayload): Promise<User> {
  const { data } = await apiClient.post<User>("/auth/register/", payload);
  return data;
}

export async function login(payload: LoginPayload): Promise<User> {
  const { data } = await apiClient.post<User>("/auth/login/", payload);
  return data;
}

export async function logout(): Promise<void> {
  await apiClient.post("/auth/logout/");
}

export async function fetchCurrentUser(): Promise<User> {
  const { data } = await apiClient.get<User>("/auth/me/");
  return data;
}

export async function updatePreferences(
  payload: Partial<UserPreferences>
): Promise<UserPreferences> {
  const { data } = await apiClient.patch<UserPreferences>("/auth/me/preferences/", payload);
  return data;
}
