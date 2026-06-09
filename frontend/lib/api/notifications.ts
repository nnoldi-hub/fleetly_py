import { api } from "@/lib/api-client";
import type { NotificationListResponse } from "@/lib/types/notification";

export const notificationsApi = {
  list: (params: { page?: number; unread_only?: boolean } = {}, token?: string) => {
    const q = new URLSearchParams();
    if (params.page) q.set("page", String(params.page));
    if (params.unread_only) q.set("unread_only", "true");
    const qs = q.toString();
    return api.get<NotificationListResponse>(`/api/v1/notifications${qs ? `?${qs}` : ""}`, token);
  },

  markRead: (id: string, token?: string) =>
    api.patch<void>(`/api/v1/notifications/${id}/read`, undefined, token),

  markAllRead: (token?: string) =>
    api.patch<void>("/api/v1/notifications/read-all", undefined, token),
};
