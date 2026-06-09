import { api } from "@/lib/api-client";
import type {
  MaintenanceCreate,
  MaintenanceListResponse,
  MaintenanceRecord,
  NextMaintenance,
} from "@/lib/types/maintenance";

const base = (vehicleId: string) => `/api/v1/vehicles/${vehicleId}/maintenance`;

export const maintenanceApi = {
  list: (vehicleId: string, token?: string) =>
    api.get<MaintenanceListResponse>(base(vehicleId), token),

  add: (vehicleId: string, data: MaintenanceCreate, token?: string) =>
    api.post<MaintenanceRecord>(base(vehicleId), data, token),

  update: (vehicleId: string, id: string, data: Partial<MaintenanceCreate>, token?: string) =>
    api.put<MaintenanceRecord>(`${base(vehicleId)}/${id}`, data, token),

  delete: (vehicleId: string, id: string, token?: string) =>
    api.delete<void>(`${base(vehicleId)}/${id}`, token),

  next: (vehicleId: string, token?: string) =>
    api.get<NextMaintenance[]>(`${base(vehicleId)}/next`, token),
};
