import axios from "axios";

const DEFAULT_BASE_URL = "http://127.0.0.1:8000/api";
const resolvedBaseUrl = import.meta.env.VITE_API_BASE_URL || DEFAULT_BASE_URL;

const client = axios.create({
  baseURL: resolvedBaseUrl,
  timeout: 20000,
});

let accessToken = "";

export function setAccessToken(token) {
  accessToken = token || "";
}

client.interceptors.request.use((config) => {
  const nextConfig = { ...config };
  nextConfig.headers = nextConfig.headers || {};
  if (accessToken) {
    nextConfig.headers.Authorization = `Bearer ${accessToken}`;
  }
  return nextConfig;
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error?.response?.data?.detail;
    const message =
      typeof detail === "string"
        ? detail
        : error?.message || "The request could not be completed.";
    return Promise.reject(new Error(message));
  },
);

export function resolveBackendAssetUrl(path) {
  if (!path) {
    return "";
  }
  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }
  const apiRoot = resolvedBaseUrl.replace(/\/api\/?$/, "");
  return `${apiRoot}${path.startsWith("/") ? path : `/${path}`}`;
}

export default client;
