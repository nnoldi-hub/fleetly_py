export type MaintenanceType =
  | "oil_change" | "tires" | "brakes" | "timing_belt"
  | "filters" | "battery" | "inspection" | "other";

export interface MaintenanceRecord {
  id: string;
  vehicle_id: string;
  maintenance_type: MaintenanceType;
  description: string | null;
  performed_date: string;
  km_at_maintenance: number;
  next_date: string | null;
  next_km: number | null;
  cost: number | null;
  service_name: string | null;
  notes: string | null;
  overdue: boolean;
}

export interface MaintenanceListResponse {
  items: MaintenanceRecord[];
  total: number;
}

export interface NextMaintenance {
  maintenance_type: MaintenanceType;
  last_performed_date: string;
  last_km: number;
  next_date: string | null;
  next_km: number | null;
  current_km: number;
  km_remaining: number | null;
  days_remaining: number | null;
  overdue_km: boolean;
  overdue_date: boolean;
}

export interface MaintenanceCreate {
  maintenance_type: MaintenanceType;
  description?: string;
  performed_date: string;
  km_at_maintenance: number;
  next_date?: string;
  next_km?: number;
  cost?: number;
  service_name?: string;
  notes?: string;
}

export const MAINTENANCE_TYPE_LABELS: Record<MaintenanceType, string> = {
  oil_change: "Schimb ulei",
  tires: "Anvelope",
  brakes: "Frâne",
  timing_belt: "Curea distribuție",
  filters: "Filtre",
  battery: "Baterie",
  inspection: "Inspecție tehnică",
  other: "Altele",
};
