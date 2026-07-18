import { mockDelay } from "./apiClient";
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

const MOCK_USER: User = {
  id: "user-1",
  name: "Amina Raza",
  email: "amina@example.com",
  avatarColor: "amber",
  plan: "Free",
  joinedAt: "2026-02-14T00:00:00Z",
  studyStreak: 12,
};

/**
 * PLACEHOLDER — replace with: return apiClient.post('/auth/login', payload)
 * Currently resolves with mock user data after a simulated delay so the UI
 * can be built and tested end-to-end before the backend exists.
 */
export async function login(payload: LoginPayload): Promise<{ user: User; token: string }> {
  await mockDelay();
  if (!payload.email || !payload.password) {
    throw new Error("Email and password are required.");
  }
  return { user: MOCK_USER, token: "mock-jwt-token" };
}

/** PLACEHOLDER — replace with: return apiClient.post('/auth/register', payload) */
export async function register(payload: RegisterPayload): Promise<{ user: User; token: string }> {
  await mockDelay();
  return { user: { ...MOCK_USER, name: payload.name, email: payload.email }, token: "mock-jwt-token" };
}

/** PLACEHOLDER — replace with: return apiClient.post('/auth/forgot-password', { email }) */
export async function requestPasswordReset(email: string): Promise<{ success: boolean }> {
  await mockDelay();
  return { success: Boolean(email) };
}

/** PLACEHOLDER — replace with: return apiClient.get('/auth/me') */
export async function getCurrentUser(): Promise<User> {
  await mockDelay(300);
  return MOCK_USER;
}

/** PLACEHOLDER — replace with: return apiClient.post('/auth/logout') */
export async function logout(): Promise<void> {
  await mockDelay(200);
}
