export interface FuelEntry {
  id: string;
  vehicle_id: string;
  entry_date: string;
  liters: number;
  cost_per_liter: number;
  total_cost: number;
  km_at_entry: number;
  fuel_type: string;
  station: string | null;
  notes: string | null;
  consumption_per_100km: number | null;
}

export interface FuelListResponse {
  items: FuelEntry[];
  total: number;
}

export interface MonthlyStats {
  month: string;
  total_liters: number;
  total_cost: number;
  avg_consumption: number | null;
}

export interface FuelStatsResponse {
  total_entries: number;
  total_liters: number;
  total_cost: number;
  avg_consumption_per_100km: number | null;
  current_month_cost: number;
  current_month_liters: number;
  monthly: MonthlyStats[];
}

export interface FuelEntryCreate {
  entry_date: string;
  liters: number;
  cost_per_liter: number;
  km_at_entry: number;
  fuel_type?: string;
  station?: string;
  notes?: string;
}

export const FUEL_TYPE_LABELS: Record<string, string> = {
  diesel: "Motorină",
  gasoline: "Benzină",
  electric: "Electric",
  hybrid: "Hibrid",
  lpg: "GPL",
};
