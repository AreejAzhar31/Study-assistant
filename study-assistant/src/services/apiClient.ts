import axios from "axios";

/**
 * Central Axios instance. Swap VITE_API_BASE_URL in .env once the backend
 * is live — every service function below already routes through this client,
 * so no call-site changes will be needed.
 */
export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "/api",
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("auth_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

/** Simulates network latency for mock service functions in dev. */
export const mockDelay = (ms = 500) => new Promise((resolve) => setTimeout(resolve, ms));
