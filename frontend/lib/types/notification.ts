export interface Notification {
  id: string;
  notif_type: "document_expiry" | "license_expiry";
  title: string;
  message: string;
  is_read: boolean;
  document_id: string | null;
  driver_id: string | null;
}

export interface NotificationListResponse {
  items: Notification[];
  total: number;
  unread_count: number;
}
