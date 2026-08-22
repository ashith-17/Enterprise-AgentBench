import { request, setToken, clearToken } from "./client";
import type { TokenResponse, User } from "../types/api";

export async function register(payload: {
  email: string;
  password: string;
  full_name: string;
  phone_number?: string;
}) {
  return request<User>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function login(username: string, password: string) {
  const body = new URLSearchParams();
  body.set("username", username);
  body.set("password", password);
  body.set("grant_type", "password");
  const result = await request<TokenResponse>("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  setToken(result.access_token);
  return result;
}

export async function me() {
  return request<User>("/auth/me");
}

export function logout() {
  clearToken();
}
