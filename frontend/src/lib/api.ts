import type { Overview, LakeListItem, Lake, Observation, ChangeFeature, Candidate, ModelStatus, Report } from "@/types";
const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export function getToken(): string | null { if (typeof window === "undefined") return null; return window.localStorage.getItem("ripple_token"); }
export function setToken(token: string) { if (typeof window !== "undefined") window.localStorage.setItem("ripple_token", token); }
export function clearToken() { if (typeof window !== "undefined") window.localStorage.removeItem("ripple_token"); }
export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = { ...(options.headers as Record<string, string> || {}) };
  if (!(options.body instanceof FormData)) headers["Content-Type"] = "application/json";
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (res.status === 401) clearToken();
  if (!res.ok) { let detail = res.statusText; try { const body = await res.json(); detail = body.detail || detail; } catch {} throw new Error(detail); }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}
export const endpoints = {
  overview: () => api<Overview>("/overview"),
  lakes: (params = "") => api<{items: LakeListItem[]; total: number; page: number; page_size: number}>(`/lakes${params}`),
  lake: (id: number) => api<Lake>(`/lakes/${id}`),
  analyze: (id: number, period = "annual") => api<any>(`/lakes/${id}/analyze?period=${period}`, { method: "POST" }),
  observations: (id: number) => api<Observation[]>(`/lakes/${id}/observations`),
  changes: (id: number) => api<ChangeFeature[]>(`/lakes/${id}/changes`),
  geojson: (id: number) => api<any>(`/lakes/${id}/geojson`),
  candidates: (params = "") => api<Candidate[]>(`/encroachments${params}`),
  candidatesGeojson: () => api<any>("/encroachments/geojson"),
  mlStatus: () => api<ModelStatus>("/ml/status"),
  reports: () => api<Report[]>("/reports"),
  officerDashboard: () => api<any>("/officer/dashboard"),
  officerCases: () => api<Candidate[]>("/officer/cases"),
  login: (email: string, password: string) => api<{access_token: string}>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
};

