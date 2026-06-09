export type DocumentType =
  | "itp" | "rca" | "casco" | "vignette"
  | "registration" | "driver_license" | "medical" | "other";

export type DocumentEntityType = "vehicle" | "driver";
export type DocumentExpiryStatus = "ok" | "expiring_soon" | "expired" | "no_expiry";

export interface Document {
  id: string;
  company_id: string;
  doc_type: DocumentType;
  entity_type: DocumentEntityType;
  vehicle_id: string | null;
  driver_id: string | null;
  expiry_date: string | null;
  file_name: string | null;
  file_size: number | null;
  notes: string | null;
  expiry_status: DocumentExpiryStatus;
}

export interface DocumentListResponse {
  items: Document[];
  total: number;
}

export const DOC_TYPE_LABELS: Record<DocumentType, string> = {
  itp: "ITP",
  rca: "RCA",
  casco: "CASCO",
  vignette: "Rovinietă",
  registration: "Carte identitate vehicul",
  driver_license: "Permis conducere",
  medical: "Aviz medical",
  other: "Altele",
};

export const EXPIRY_STATUS_COLORS: Record<DocumentExpiryStatus, string> = {
  ok: "bg-green-100 text-green-700",
  expiring_soon: "bg-yellow-100 text-yellow-700",
  expired: "bg-red-100 text-red-700",
  no_expiry: "bg-gray-100 text-gray-500",
};

export const EXPIRY_STATUS_LABELS: Record<DocumentExpiryStatus, string> = {
  ok: "Valabil",
  expiring_soon: "Expiră curând",
  expired: "Expirat",
  no_expiry: "Fără expirare",
};
