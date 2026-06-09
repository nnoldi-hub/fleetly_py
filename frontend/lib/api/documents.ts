import { api } from "@/lib/api-client";
import type { Document, DocumentListResponse } from "@/lib/types/document";

export const documentsApi = {
  list: (params: { vehicle_id?: string; driver_id?: string }, token?: string) => {
    const q = new URLSearchParams();
    if (params.vehicle_id) q.set("vehicle_id", params.vehicle_id);
    if (params.driver_id) q.set("driver_id", params.driver_id);
    const qs = q.toString();
    return api.get<DocumentListResponse>(`/api/v1/documents${qs ? `?${qs}` : ""}`, token);
  },

  upload: async (formData: FormData, token?: string): Promise<Document> => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const headers: Record<string, string> = {};
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const res = await fetch(`${API_URL}/api/v1/documents`, {
      method: "POST",
      headers,
      credentials: "include",
      body: formData,
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      const { ApiError } = await import("@/lib/api-client");
      throw new ApiError(res.status, (data as { detail?: string })?.detail ?? "Eroare upload", data);
    }
    return res.json();
  },

  delete: (id: string, token?: string) =>
    api.delete<void>(`/api/v1/documents/${id}`, token),

  downloadUrl: (id: string) => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    return `${API_URL}/api/v1/documents/${id}/download`;
  },
};
