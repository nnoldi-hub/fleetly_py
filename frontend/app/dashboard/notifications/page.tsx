"use client";

import { useCallback, useEffect, useState } from "react";
import { notificationsApi } from "@/lib/api/notifications";
import { useAuth } from "@/hooks/use-auth";
import type { Notification } from "@/lib/types/notification";

export default function NotificationsPage() {
  const { accessToken } = useAuth();
  const [items, setItems] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    try {
      const data = await notificationsApi.list({}, accessToken);
      setItems(data.items);
      setUnreadCount(data.unread_count);
    } finally {
      setLoading(false);
    }
  }, [accessToken]);

  useEffect(() => { load(); }, [load]);

  const handleMarkAll = async () => {
    if (!accessToken) return;
    await notificationsApi.markAllRead(accessToken);
    setItems((prev) => prev.map((n) => ({ ...n, is_read: true })));
    setUnreadCount(0);
  };

  const handleMarkOne = async (id: string) => {
    if (!accessToken) return;
    await notificationsApi.markRead(id, accessToken);
    setItems((prev) => prev.map((n) => n.id === id ? { ...n, is_read: true } : n));
    setUnreadCount((c) => Math.max(0, c - 1));
  };

  return (
    <div className="p-8 max-w-2xl">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Notificări</h1>
          {unreadCount > 0 && (
            <p className="text-sm text-gray-500 mt-0.5">{unreadCount} necitite</p>
          )}
        </div>
        {unreadCount > 0 && (
          <button
            onClick={handleMarkAll}
            className="text-sm text-blue-600 hover:underline font-medium"
          >
            Marchează toate ca citite
          </button>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-12 text-center text-gray-400 text-sm">Se încarcă...</div>
        ) : items.length === 0 ? (
          <div className="p-12 text-center text-gray-400 text-sm">Nicio notificare.</div>
        ) : (
          <ul className="divide-y divide-gray-100">
            {items.map((n) => (
              <li
                key={n.id}
                className={`flex items-start gap-3 px-6 py-4 ${!n.is_read ? "bg-blue-50" : ""}`}
              >
                <div
                  className={`w-2 h-2 rounded-full mt-2 shrink-0 ${
                    !n.is_read ? "bg-blue-500" : "bg-gray-200"
                  }`}
                />
                <div className="flex-1 min-w-0">
                  <p className={`text-sm font-medium ${n.is_read ? "text-gray-600" : "text-gray-900"}`}>
                    {n.title}
                  </p>
                  <p
                    className="text-xs text-gray-500 mt-0.5"
                    dangerouslySetInnerHTML={{ __html: n.message }}
                  />
                </div>
                {!n.is_read && (
                  <button
                    onClick={() => handleMarkOne(n.id)}
                    className="text-xs text-blue-600 hover:underline shrink-0"
                  >
                    Citit
                  </button>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
