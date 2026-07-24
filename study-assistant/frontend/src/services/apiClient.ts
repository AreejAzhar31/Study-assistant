import axios, { type AxiosInstance } from "axios";

/**
 * Two backing services:
 *  - Module 2 (backend): auth, subjects, study packs, notes, flashcards,
 *    cheat sheets, resources, favorites, progress, history, chat storage.
 *  - Module 3 (AI service): search, generation, chat replies, file upload.
 *
 * Both share the same access token — the AI service never authenticates on
 * its own behalf, it forwards whatever token the frontend already has.
 */
export const BACKEND_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
export const AI_BASE_URL = import.meta.env.VITE_AI_BASE_URL ?? "http://localhost:8001/api/v1";

const ACCESS_TOKEN_KEY = "auth_token";
const REFRESH_TOKEN_KEY = "refresh_token";

export function getAccessToken(): string | null {
  return localStorage.getItem(ACCESS_TOKEN_KEY);
}
export function getRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY);
}
export function setTokens(accessToken: string, refreshToken: string) {
  localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
  localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
}
export function clearTokens() {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

function createClient(baseURL: string): AxiosInstance {
  const client = axios.create({ baseURL, timeout: 30000, headers: { "Content-Type": "application/json" } });

  client.interceptors.request.use((config) => {
    const token = getAccessToken();
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
  });

  // Auto-refresh once on a 401, then retry the original request.
  let refreshPromise: Promise<string | null> | null = null;

  client.interceptors.response.use(
    (response) => response,
    async (error) => {
      const original = error.config;
      if (error.response?.status === 401 && !original._retry) {
        original._retry = true;
        const refreshToken = getRefreshToken();
        if (!refreshToken) {
          clearTokens();
          return Promise.reject(error);
        }
        try {
          if (!refreshPromise) {
            refreshPromise = axios
              .post(`${BACKEND_BASE_URL}/auth/refresh`, { refresh_token: refreshToken })
              .then((res) => {
                setTokens(res.data.access_token, res.data.refresh_token);
                return res.data.access_token as string;
              })
              .catch(() => {
                clearTokens();
                return null;
              })
              .finally(() => {
                refreshPromise = null;
              });
          }
          const newToken = await refreshPromise;
          if (!newToken) return Promise.reject(error);
          original.headers.Authorization = `Bearer ${newToken}`;
          return client(original);
        } catch {
          clearTokens();
          return Promise.reject(error);
        }
      }
      return Promise.reject(error);
    }
  );

  return client;
}

/** Talks to the Module 2 backend. */
export const apiClient = createClient(BACKEND_BASE_URL);

/** Talks to the Module 3 AI service. */
export const aiClient = createClient(AI_BASE_URL);

/** Extracts a readable message from a failed Axios call. */
export function extractErrorMessage(error: unknown, fallback = "Something went wrong. Please try again."): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
    if (error.message) return error.message;
  }
  return fallback;
}
