/**
 * Resolves the backend API base URL dynamically:
 * - Uses NEXT_PUBLIC_API_URL if explicitly provided
 * - Uses http://localhost:8000 during local Next.js dev (port 3000 -> 8000)
 * - Uses relative paths ("") on Vercel / production so /api/* rewrites route cleanly
 */
export function getApiBaseUrl(): string {
  const envUrl = process.env.NEXT_PUBLIC_API_URL?.trim();
  if (envUrl) return envUrl.replace(/\/+$/, "");

  if (typeof window !== "undefined") {
    const host = window.location.hostname;
    if (host === "localhost" || host === "127.0.0.1") {
      return "http://localhost:8000";
    }
  }
  return "";
}

export function apiUrl(path: string): string {
  const normalized = path.startsWith("/") ? path : `/${path}`;
  return `${getApiBaseUrl()}${normalized}`;
}

export function getChatWebSocketUrl(): string | null {
  if (typeof window === "undefined") return null;
  const host = window.location.hostname;
  // Standard Vercel serverless Python functions stream via SSE rather than persistent WebSockets
  if (host === "localhost" || host === "127.0.0.1") {
    return "ws://localhost:8000/api/chat/ws";
  }
  return null;
}
