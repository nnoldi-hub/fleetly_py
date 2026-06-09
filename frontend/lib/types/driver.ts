export type LicenseCategory = "A" | "A1" | "A2" | "B" | "BE" | "C" | "CE" | "D" | "DE";
export type LicenseStatus = "ok" | "expiring_soon" | "expired";

export interface Driver {
  id: string;
  company_id: string;
  full_name: string;
  email: string | null;
  phone: string | null;
  license_number: string | null;
  license_category: LicenseCategory | null;
  license_expiry: string | null;
  assigned_vehicle_id: string | null;
  license_status: LicenseStatus;
}

export interface DriverListResponse {
  items: Driver[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface DriverCreate {
  full_name: string;
  email?: string;
  phone?: string;
  cnp?: string;
  license_number?: string;
  license_category?: LicenseCategory;
  license_expiry?: string;
  assigned_vehicle_id?: string;
}

export type DriverUpdate = Partial<DriverCreate>;

export const LICENSE_STATUS_LABELS: Record<LicenseStatus, string> = {
  ok: "Valabil",
  expiring_soon: "Expiră curând",
  expired: "Expirat",
};

export const LICENSE_STATUS_COLORS: Record<LicenseStatus, string> = {
  ok: "bg-green-100 text-green-700",
  expiring_soon: "bg-yellow-100 text-yellow-700",
  expired: "bg-red-100 text-red-700",
};

export const LICENSE_CATEGORIES: LicenseCategory[] = [
  "A", "A1", "A2", "B", "BE", "C", "CE", "D", "DE",
];
