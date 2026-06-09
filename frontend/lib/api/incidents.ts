import { api } from "@/lib/api-client";
import type { Incident, IncidentListResponse } from "@/lib/types/incident";

interface ListParams {
  page?: number;
  vehicle_id?: string;
  driver_id?: string;
  status?: string;
  date_from?: string;
  date_to?: string;
  search?: string;
}

function buildQuery(params: ListParams): string {
  const q = new URLSearchParams();
  if (params.page) q.set("page", String(params.page));
  if (params.vehicle_id) q.set("vehicle_id", params.vehicle_id);
  if (params.driver_id) q.set("driver_id", params.driver_id);
  if (params.status) q.set("status", params.status);
  if (params.date_from) q.set("date_from", params.date_from);
  if (params.date_to) q.set("date_to", params.date_to);
  if (params.search) q.set("search", params.search);
  const str = q.toString();
  return str ? `?${str}` : "";
}

export const incidentsApi = {
  list: (params: ListParams = {}, token?: string) =>
    api.get<IncidentListResponse>(`/api/v1/incidents${buildQuery(params)}`, token),

  get: (id: string, token?: string) =>
    api.get<Incident>(`/api/v1/incidents/${id}`, token),

  create: async (formData: FormData, token?: string): Promise<Incident> => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const headers: Record<string, string> = {};
    if (token) headers["Authorization"] = `Bearer ${token}`;
    const res = await fetch(`${API_URL}/api/v1/incidents`, {
      method: "POST",
      headers,
      credentials: "include",
      body: formData,
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      const { ApiError } = await import("@/lib/api-client");
      throw new ApiError(res.status, (data as { detail?: string })?.detail ?? "Eroare", data);
    }
    return res.json();
  },

  update: (id: string, data: object, token?: string) =>
    api.put<Incident>(`/api/v1/incidents/${id}`, data, token),

  delete: (id: string, token?: string) =>
    api.delete<void>(`/api/v1/incidents/${id}`, token),
};
