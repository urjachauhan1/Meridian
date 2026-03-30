/**
 * Client-side authentication helpers.
 * Manages the JWT token in localStorage and provides auth state utilities.
 */

import { authApi } from "./api";
import type { User } from "@/types";

const TOKEN_KEY = "meridian_token";

/** Store the JWT token in localStorage. */
export function setToken(token: string): void {
  if (typeof window !== "undefined") {
    localStorage.setItem(TOKEN_KEY, token);
  }
}

/** Retrieve the stored JWT token. */
export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

/** Remove the JWT token (logout). */
export function clearToken(): void {
  if (typeof window !== "undefined") {
    localStorage.removeItem(TOKEN_KEY);
  }
}

/** Check if the user is currently authenticated (token present). */
export function isAuthenticated(): boolean {
  return getToken() !== null;
}

/**
 * Perform full login: call API, store token, return user profile.
 * @throws AxiosError on invalid credentials.
 */
export async function login(email: string, password: string): Promise<User> {
  const token = await authApi.login({ email, password });
  setToken(token.access_token);
  const user = await authApi.me();
  return user;
}

/**
 * Perform full registration: create account, auto-login, return user.
 */
export async function register(
  email: string,
  password: string,
  fullName: string
): Promise<User> {
  await authApi.register({ email, password, full_name: fullName });
  return login(email, password);
}

/** Clear token and redirect to login page. */
export function logout(): void {
  clearToken();
  if (typeof window !== "undefined") {
    window.location.href = "/login";
  }
}
