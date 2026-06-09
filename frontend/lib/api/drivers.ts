import { api } from "@/lib/api-client";
import type { Driver, DriverCreate, DriverListResponse, DriverUpdate } from "@/lib/types/driver";

interface ListParams {
  page?: number;
  page_size?: number;
  search?: string;
  expiring_only?: boolean;
}

function buildQuery(params: ListParams): string {
  const q = new URLSearchParams();
  if (params.page) q.set("page", String(params.page));
  if (params.page_size) q.set("page_size", String(params.page_size));
  if (params.search) q.set("search", params.search);
  if (params.expiring_only) q.set("expiring_only", "true");
  const str = q.toString();
  return str ? `?${str}` : "";
}

export const driversApi = {
  list: (params: ListParams = {}, token?: string) =>
    api.get<DriverListResponse>(`/api/v1/drivers${buildQuery(params)}`, token),

  get: (id: string, token?: string) =>
    api.get<Driver>(`/api/v1/drivers/${id}`, token),

  create: (data: DriverCreate, token?: string) =>
    api.post<Driver>("/api/v1/drivers", data, token),

  update: (id: string, data: DriverUpdate, token?: string) =>
    api.put<Driver>(`/api/v1/drivers/${id}`, data, token),

  delete: (id: string, token?: string) =>
    api.delete<void>(`/api/v1/drivers/${id}`, token),
};
