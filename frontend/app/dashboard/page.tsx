"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from "recharts";
import { useAuth } from "@/hooks/use-auth";
import { dashboardApi, type DashboardStats } from "@/lib/api/dashboard";

interface KpiCard {
  label: string;
  value: string;
  sub?: string;
  href?: string;
  alert?: boolean;
}

export default function DashboardPage() {
  const { user, company, accessToken } = useAuth();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!accessToken) return;
    dashboardApi.stats(accessToken)
      .then(setStats)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [accessToken]);

  const kpis: KpiCard[] = stats
    ? [
        {
          label: "Vehicule active",
          value: String(stats.vehicles.active),
          sub: `din ${stats.vehicles.total} total`,
          href: "/dashboard/vehicles",
        },
        {
          label: "Documente expirate",
          value: String(stats.documents.expired),
          sub: `${stats.documents.expiring_soon} expiră în 30 zile`,
          href: "/dashboard/notifications",
          alert: stats.documents.expired > 0,
        },
        {
          label: "Incidente deschise",
          value: String(stats.incidents.open),
          href: "/dashboard/incidents",
          alert: stats.incidents.open > 0,
        },
        {
          label: "Costuri luna curentă",
          value: `${stats.costs.total_this_month.toLocaleString("ro-RO", { minimumFractionDigits: 2 })} RON`,
          sub: `combustibil + mentenanță`,
        },
      ]
    : [
        { label: "Vehicule active", value: "—" },
        { label: "Documente expirate", value: "—" },
        { label: "Incidente deschise", value: "—" },
        { label: "Costuri luna curentă", value: "—" },
      ];

  const chartData = stats?.monthly_costs.map((m) => ({
    luna: m.month.slice(5), // "06"
    "Combustibil (RON)": m.fuel_cost,
  })) ?? [];

  return (
    <div className="p-8">
      {/* Header */}
      <div className="flex items-start justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Bun venit, {user?.full_name ?? ""}!
          </h1>
          <p className="text-gray-500 mt-1">{company?.name}</p>
        </div>
        <Link
          href="/dashboard/reports"
          className="flex items-center gap-2 text-sm text-blue-600 hover:text-blue-700 font-medium border border-blue-200 rounded-lg px-4 py-2 hover:bg-blue-50 transition-colors"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          Rapoarte PDF
        </Link>
      </div>

      {/* KPI cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {kpis.map((card) => {
          const inner = (
            <div
              className={`bg-white rounded-xl border p-5 shadow-sm h-full transition-colors ${
                card.alert
                  ? "border-red-200 bg-red-50"
                  : card.href
                  ? "border-gray-200 hover:border-blue-300"
                  : "border-gray-200"
              }`}
            >
              <p className="text-sm text-gray-500">{card.label}</p>
              <p
                className={`text-3xl font-bold mt-1 ${
                  card.alert ? "text-red-600" : "text-gray-900"
                }`}
              >
                {loading ? "…" : card.value}
              </p>
              {card.sub && (
                <p className="text-xs text-gray-400 mt-1">{card.sub}</p>
              )}
            </div>
          );

          return card.href ? (
            <Link key={card.label} href={card.href} className="block">
              {inner}
            </Link>
          ) : (
            <div key={card.label}>{inner}</div>
          );
        })}
      </div>

      {/* Grafic costuri lunare */}
      {chartData.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 mb-8">
          <h2 className="text-base font-semibold text-gray-800 mb-4">
            Costuri combustibil — ultimele 6 luni
          </h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={chartData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="luna" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} unit=" RON" width={80} />
              <Tooltip formatter={(v: number) => [`${v.toFixed(2)} RON`, "Combustibil"]} />
              <Bar dataKey="Combustibil (RON)" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Alerte rapide */}
      {stats && (stats.documents.expired > 0 || stats.drivers.license_expiring_soon > 0) && (
        <div className="space-y-2">
          <h2 className="text-base font-semibold text-gray-800 mb-2">Alerte</h2>
          {stats.documents.expired > 0 && (
            <Link href="/dashboard/notifications"
              className="flex items-center gap-3 bg-red-50 border border-red-200 rounded-xl px-4 py-3 hover:bg-red-100 transition-colors">
              <div className="w-2 h-2 rounded-full bg-red-500 shrink-0" />
              <p className="text-sm text-red-700">
                <strong>{stats.documents.expired}</strong>{" "}
                {stats.documents.expired === 1 ? "document expirat" : "documente expirate"} —{" "}
                acționează acum
              </p>
            </Link>
          )}
          {stats.drivers.license_expiring_soon > 0 && (
            <Link href="/dashboard/drivers"
              className="flex items-center gap-3 bg-yellow-50 border border-yellow-200 rounded-xl px-4 py-3 hover:bg-yellow-100 transition-colors">
              <div className="w-2 h-2 rounded-full bg-yellow-500 shrink-0" />
              <p className="text-sm text-yellow-700">
                <strong>{stats.drivers.license_expiring_soon}</strong>{" "}
                {stats.drivers.license_expiring_soon === 1
                  ? "șofer cu permisul"
                  : "șoferi cu permisul"}{" "}
                expirat sau care expiră în 30 zile
              </p>
            </Link>
          )}
        </div>
      )}
    </div>
  );
}

