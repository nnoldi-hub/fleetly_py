import { api } from "@/lib/api-client";
import type { Vehicle, VehicleCreate, VehicleListResponse, VehicleUpdate } from "@/lib/types/vehicle";

interface ListParams {
  page?: number;
  page_size?: number;
  status?: string;
  make?: string;
  search?: string;
}

function buildQuery(params: ListParams): string {
  const q = new URLSearchParams();
  if (params.page) q.set("page", String(params.page));
  if (params.page_size) q.set("page_size", String(params.page_size));
  if (params.status) q.set("status", params.status);
  if (params.make) q.set("make", params.make);
  if (params.search) q.set("search", params.search);
  const str = q.toString();
  return str ? `?${str}` : "";
}

export const vehiclesApi = {
  list: (params: ListParams = {}, token?: string) =>
    api.get<VehicleListResponse>(`/api/v1/vehicles${buildQuery(params)}`, token),

  get: (id: string, token?: string) =>
    api.get<Vehicle>(`/api/v1/vehicles/${id}`, token),

  create: (data: VehicleCreate, token?: string) =>
    api.post<Vehicle>("/api/v1/vehicles", data, token),

  update: (id: string, data: VehicleUpdate, token?: string) =>
    api.put<Vehicle>(`/api/v1/vehicles/${id}`, data, token),

  delete: (id: string, token?: string) =>
    api.delete<void>(`/api/v1/vehicles/${id}`, token),
};
