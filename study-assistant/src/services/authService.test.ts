import { describe, it, expect, vi, beforeEach } from "vitest";

vi.mock("./apiClient", async () => {
  const actual = await vi.importActual<typeof import("./apiClient")>("./apiClient");
  return {
    ...actual,
    apiClient: { post: vi.fn(), get: vi.fn() },
    setTokens: vi.fn(),
    clearTokens: vi.fn(),
    getRefreshToken: vi.fn(() => "fake-refresh-token"),
  };
});

import { apiClient, setTokens, clearTokens } from "./apiClient";
import * as authService from "./authService";

const backendUser = {
  id: "user-1",
  name: "Amina Raza",
  email: "amina@example.com",
  avatar_color: "amber",
  plan: "Free",
  study_streak: 3,
  created_at: "2026-01-01T00:00:00Z",
};

describe("authService.login", () => {
  beforeEach(() => vi.clearAllMocks());

  it("stores tokens and returns a mapped user on success", async () => {
    (apiClient.post as ReturnType<typeof vi.fn>).mockResolvedValue({
      data: { access_token: "at", refresh_token: "rt", user: backendUser },
    });

    const result = await authService.login({ email: "amina@example.com", password: "x" });

    expect(setTokens).toHaveBeenCalledWith("at", "rt");
    expect(result.user.email).toBe("amina@example.com");
    expect(result.user.avatarColor).toBe("amber");
    expect(result.user.studyStreak).toBe(3);
  });

  it("throws a readable error on failure", async () => {
    (apiClient.post as ReturnType<typeof vi.fn>).mockRejectedValue({
      isAxiosError: true,
      response: { data: { detail: "Incorrect email or password" } },
    });

    await expect(authService.login({ email: "x@example.com", password: "wrong" })).rejects.toThrow();
  });
});

describe("authService.register", () => {
  beforeEach(() => vi.clearAllMocks());

  it("stores tokens and returns a mapped user", async () => {
    (apiClient.post as ReturnType<typeof vi.fn>).mockResolvedValue({
      data: { access_token: "at2", refresh_token: "rt2", user: backendUser },
    });

    const result = await authService.register({ name: "Amina Raza", email: "amina@example.com", password: "ValidPass1" });

    expect(setTokens).toHaveBeenCalledWith("at2", "rt2");
    expect(result.user.name).toBe("Amina Raza");
  });
});

describe("authService.logout", () => {
  beforeEach(() => vi.clearAllMocks());

  it("clears tokens even if the API call fails", async () => {
    (apiClient.post as ReturnType<typeof vi.fn>).mockRejectedValue(new Error("network error"));
    await authService.logout().catch(() => {});
    expect(clearTokens).toHaveBeenCalled();
  });

  it("clears tokens on success", async () => {
    (apiClient.post as ReturnType<typeof vi.fn>).mockResolvedValue({ data: {} });
    await authService.logout();
    expect(clearTokens).toHaveBeenCalled();
  });
});
