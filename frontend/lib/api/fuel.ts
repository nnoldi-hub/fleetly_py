import { api } from "@/lib/api-client";
import type { FuelEntryCreate, FuelListResponse, FuelStatsResponse, FuelEntry } from "@/lib/types/fuel";

const base = (vehicleId: string) => `/api/v1/vehicles/${vehicleId}/fuel`;

export const fuelApi = {
  list: (vehicleId: string, token?: string) =>
    api.get<FuelListResponse>(base(vehicleId), token),

  add: (vehicleId: string, data: FuelEntryCreate, token?: string) =>
    api.post<FuelEntry>(base(vehicleId), data, token),

  update: (vehicleId: string, entryId: string, data: Partial<FuelEntryCreate>, token?: string) =>
    api.put<FuelEntry>(`${base(vehicleId)}/${entryId}`, data, token),

  delete: (vehicleId: string, entryId: string, token?: string) =>
    api.delete<void>(`${base(vehicleId)}/${entryId}`, token),

  stats: (vehicleId: string, token?: string) =>
    api.get<FuelStatsResponse>(`${base(vehicleId)}/stats`, token),
};
