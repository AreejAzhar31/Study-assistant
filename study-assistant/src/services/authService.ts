import { apiClient, clearTokens, extractErrorMessage, getRefreshToken, setTokens } from "./apiClient";
import type { User } from "@/types";

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload {
  name: string;
  email: string;
  password: string;
}

interface BackendUser {
  id: string;
  name: string;
  email: string;
  avatar_color: string;
  plan: string;
  study_streak: number;
  created_at: string;
}

function mapUser(u: BackendUser): User {
  return {
    id: u.id,
    name: u.name,
    email: u.email,
    avatarColor: u.avatar_color,
    plan: (u.plan as User["plan"]) ?? "Free",
    joinedAt: u.created_at,
    studyStreak: u.study_streak,
  };
}

export async function login(payload: LoginPayload): Promise<{ user: User; token: string }> {
  try {
    const { data } = await apiClient.post("/auth/login", payload);
    setTokens(data.access_token, data.refresh_token);
    return { user: mapUser(data.user), token: data.access_token };
  } catch (error) {
    throw new Error(extractErrorMessage(error, "Incorrect email or password."));
  }
}

export async function register(payload: RegisterPayload): Promise<{ user: User; token: string }> {
  try {
    const { data } = await apiClient.post("/auth/register", payload);
    setTokens(data.access_token, data.refresh_token);
    return { user: mapUser(data.user), token: data.access_token };
  } catch (error) {
    throw new Error(extractErrorMessage(error, "Unable to create your account."));
  }
}

/**
 * PLACEHOLDER — the backend does not implement an email-based password reset
 * flow (no email service wired up). This keeps the Forgot Password UI
 * functional without promising something that isn't actually sent.
 */
export async function requestPasswordReset(email: string): Promise<{ success: boolean }> {
  await new Promise((r) => setTimeout(r, 400));
  return { success: Boolean(email) };
}

export async function getCurrentUser(): Promise<User> {
  const { data } = await apiClient.get("/auth/me");
  return mapUser(data);
}

export async function logout(): Promise<void> {
  const refreshToken = getRefreshToken();
  try {
    if (refreshToken) await apiClient.post("/auth/logout", { refresh_token: refreshToken });
  } finally {
    clearTokens();
  }
}
