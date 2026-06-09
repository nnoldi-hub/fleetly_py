export type IncidentType =
  | "accident" | "theft" | "vandalism"
  | "breakdown" | "traffic_fine" | "other";

export type IncidentStatus = "open" | "investigating" | "resolved";

export interface Incident {
  id: string;
  company_id: string;
  vehicle_id: string;
  driver_id: string | null;
  incident_type: IncidentType;
  status: IncidentStatus;
  incident_date: string;
  description: string;
  location: string | null;
  estimated_cost: number | null;
  final_cost: number | null;
  resolution_notes: string | null;
  file_name: string | null;
}

export interface IncidentListResponse {
  items: Incident[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export const INCIDENT_TYPE_LABELS: Record<IncidentType, string> = {
  accident: "Accident",
  theft: "Furt",
  vandalism: "Vandalism",
  breakdown: "Defecțiune",
  traffic_fine: "Amendă circulație",
  other: "Altele",
};

export const INCIDENT_STATUS_LABELS: Record<IncidentStatus, string> = {
  open: "Deschis",
  investigating: "În investigație",
  resolved: "Rezolvat",
};

export const INCIDENT_STATUS_COLORS: Record<IncidentStatus, string> = {
  open: "bg-red-100 text-red-700",
  investigating: "bg-yellow-100 text-yellow-700",
  resolved: "bg-green-100 text-green-700",
};
