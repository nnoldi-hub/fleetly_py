import { api } from "@/lib/api-client";

export interface DashboardStats {
  vehicles: { total: number; active: number; in_repair: number };
  documents: { expired: number; expiring_soon: number };
  incidents: { open: number };
  costs: { fuel_this_month: number; maintenance_this_month: number; total_this_month: number };
  drivers: { license_expiring_soon: number };
  monthly_costs: { month: string; fuel_cost: number }[];
}

export const dashboardApi = {
  stats: (token?: string) =>
    api.get<DashboardStats>("/api/v1/dashboard/stats", token),
};

export const reportsApi = {
  vehiclePdfUrl: (vehicleId: string) => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    return `${API_URL}/api/v1/reports/vehicles/${vehicleId}/pdf`;
  },
  fleetPdfUrl: (from?: string, to?: string) => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const q = new URLSearchParams();
    if (from) q.set("period_from", from);
    if (to) q.set("period_to", to);
    const qs = q.toString();
    return `${API_URL}/api/v1/reports/fleet/pdf${qs ? `?${qs}` : ""}`;
  },
  fuelCsvUrl: (vehicleId: string) => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    return `${API_URL}/api/v1/reports/vehicles/${vehicleId}/fuel/csv`;
  },
};
