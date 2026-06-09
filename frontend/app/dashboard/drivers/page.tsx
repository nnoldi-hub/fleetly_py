"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { driversApi } from "@/lib/api/drivers";
import { useAuth } from "@/hooks/use-auth";
import { LicenseBadge } from "@/components/ui/license-badge";
import { DriverForm } from "@/components/drivers/driver-form";
import type { Driver } from "@/lib/types/driver";

export default function DriversPage() {
  const { accessToken } = useAuth();
  const [drivers, setDrivers] = useState<Driver[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [search, setSearch] = useState("");
  const [expiringOnly, setExpiringOnly] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    try {
      const data = await driversApi.list(
        { page, page_size: 20, search: search || undefined, expiring_only: expiringOnly },
        accessToken
      );
      setDrivers(data.items);
      setTotal(data.total);
      setPages(data.pages);
    } finally {
      setLoading(false);
    }
  }, [accessToken, page, search, expiringOnly]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    setPage(1);
  }, [search, expiringOnly]);

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Șoferi</h1>
          <p className="text-sm text-gray-500 mt-0.5">{total} șoferi în evidență</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          Șofer nou
        </button>
      </div>

      {/* Filtre */}
      <div className="flex gap-3 mb-6">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Caută după nume sau email..."
          className="flex-1 max-w-sm px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <label className="flex items-center gap-2 text-sm text-gray-600 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={expiringOnly}
            onChange={(e) => setExpiringOnly(e.target.checked)}
            className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
          />
          Permise expirate / aproape expirate
        </label>
      </div>

      {/* Tabel */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-12 text-center text-gray-400 text-sm">Se încarcă...</div>
        ) : drivers.length === 0 ? (
          <div className="p-12 text-center">
            <p className="text-gray-400 text-sm">Niciun șofer găsit.</p>
            <button
              onClick={() => setShowForm(true)}
              className="mt-3 text-blue-600 text-sm hover:underline"
            >
              Adaugă primul șofer
            </button>
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Nume</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Contact</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Permis</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Exp. permis</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Status</th>
                <th className="w-12" />
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {drivers.map((d) => (
                <tr key={d.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 font-medium text-gray-900">{d.full_name}</td>
                  <td className="px-4 py-3 text-gray-500">
                    <div>{d.email ?? "—"}</div>
                    <div className="text-xs">{d.phone ?? ""}</div>
                  </td>
                  <td className="px-4 py-3 text-gray-600">
                    {d.license_category
                      ? `Cat. ${d.license_category}${d.license_number ? ` · ${d.license_number}` : ""}`
                      : "—"}
                  </td>
                  <td className="px-4 py-3 text-gray-600">
                    {d.license_expiry
                      ? new Date(d.license_expiry).toLocaleDateString("ro-RO")
                      : "—"}
                  </td>
                  <td className="px-4 py-3">
                    <LicenseBadge status={d.license_status} />
                  </td>
                  <td className="px-4 py-3">
                    <Link
                      href={`/dashboard/drivers/${d.id}`}
                      className="text-blue-600 hover:text-blue-700 font-medium"
                    >
                      Detalii
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Paginare */}
      {pages > 1 && (
        <div className="flex items-center justify-center gap-2 mt-4">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
            className="px-3 py-1.5 border border-gray-300 rounded text-sm disabled:opacity-40 hover:bg-gray-50"
          >
            ← Anterior
          </button>
          <span className="text-sm text-gray-600">
            Pagina {page} din {pages}
          </span>
          <button
            onClick={() => setPage((p) => Math.min(pages, p + 1))}
            disabled={page === pages}
            className="px-3 py-1.5 border border-gray-300 rounded text-sm disabled:opacity-40 hover:bg-gray-50"
          >
            Următor →
          </button>
        </div>
      )}

      {showForm && <DriverForm onClose={() => setShowForm(false)} onSaved={load} />}
    </div>
  );
}
