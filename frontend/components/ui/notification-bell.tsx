"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { notificationsApi } from "@/lib/api/notifications";
import { useAuth } from "@/hooks/use-auth";
import type { Notification } from "@/lib/types/notification";

export function NotificationBell() {
  const { accessToken } = useAuth();
  const [unreadCount, setUnreadCount] = useState(0);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  const load = useCallback(async () => {
    if (!accessToken) return;
    try {
      const data = await notificationsApi.list({ page_size: 10 } as never, accessToken);
      setUnreadCount(data.unread_count);
      setNotifications(data.items.slice(0, 8));
    } catch {}
  }, [accessToken]);

  useEffect(() => {
    load();
    const interval = setInterval(load, 60_000); // refresh la 60s
    return () => clearInterval(interval);
  }, [load]);

  // Închide la click în afară
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleMarkAllRead = async () => {
    if (!accessToken) return;
    await notificationsApi.markAllRead(accessToken);
    setUnreadCount(0);
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
  };

  return (
    <div ref={ref} className="relative">
      <button
        onClick={() => setOpen((v) => !v)}
        className="relative p-2 text-gray-300 hover:text-white transition-colors"
        aria-label="Notificări"
      >
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
          />
        </svg>
        {unreadCount > 0 && (
          <span className="absolute top-1 right-1 w-4 h-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center font-bold">
            {unreadCount > 9 ? "9+" : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 mt-1 w-80 bg-white rounded-xl shadow-lg border border-gray-200 z-50 overflow-hidden">
          <div className="flex items-center justify-between px-4 py-3 border-b">
            <span className="font-semibold text-sm text-gray-900">Notificări</span>
            {unreadCount > 0 && (
              <button
                onClick={handleMarkAllRead}
                className="text-xs text-blue-600 hover:underline"
              >
                Marchează toate ca citite
              </button>
            )}
          </div>

          {notifications.length === 0 ? (
            <div className="px-4 py-6 text-center text-sm text-gray-400">
              Nicio notificare.
            </div>
          ) : (
            <ul className="divide-y divide-gray-100 max-h-72 overflow-y-auto">
              {notifications.map((n) => (
                <li
                  key={n.id}
                  className={`px-4 py-3 text-sm ${n.is_read ? "text-gray-500" : "text-gray-900 bg-blue-50"}`}
                >
                  <p className="font-medium">{n.title}</p>
                  <p
                    className="text-xs mt-0.5 text-gray-500"
                    dangerouslySetInnerHTML={{ __html: n.message }}
                  />
                </li>
              ))}
            </ul>
          )}

          <div className="px-4 py-2 border-t text-center">
            <Link
              href="/dashboard/notifications"
              onClick={() => setOpen(false)}
              className="text-xs text-blue-600 hover:underline"
            >
              Vezi toate notificările →
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
