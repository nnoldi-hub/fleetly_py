export type VehicleStatus = "active" | "in_repair" | "retired";
export type FuelType = "gasoline" | "diesel" | "electric" | "hybrid" | "lpg";

export interface Vehicle {
  id: string;
  company_id: string;
  plate_number: string;
  vin: string | null;
  make: string;
  model: string;
  year: number;
  color: string | null;
  fuel_type: FuelType;
  status: VehicleStatus;
  current_km: number;
  purchase_date: string | null;
  purchase_price: number | null;
}

export interface VehicleListResponse {
  items: Vehicle[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface VehicleCreate {
  plate_number: string;
  vin?: string;
  make: string;
  model: string;
  year: number;
  color?: string;
  fuel_type?: FuelType;
  status?: VehicleStatus;
  current_km?: number;
  purchase_date?: string;
  purchase_price?: number;
}

export type VehicleUpdate = Partial<VehicleCreate>;

export const STATUS_LABELS: Record<VehicleStatus, string> = {
  active: "Activ",
  in_repair: "În reparație",
  retired: "Retras",
};

export const STATUS_COLORS: Record<VehicleStatus, string> = {
  active: "bg-green-100 text-green-700",
  in_repair: "bg-yellow-100 text-yellow-700",
  retired: "bg-gray-100 text-gray-500",
};

export const FUEL_LABELS: Record<FuelType, string> = {
  gasoline: "Benzină",
  diesel: "Motorină",
  electric: "Electric",
  hybrid: "Hibrid",
  lpg: "GPL",
};
