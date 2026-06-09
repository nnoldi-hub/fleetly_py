"use client";

import Link from "next/link";
import { useEffect, useState, useCallback } from "react";
import { vehiclesApi } from "@/lib/api/vehicles";
import { useAuth } from "@/hooks/use-auth";
import { StatusBadge } from "@/components/ui/status-badge";
import { VehicleForm } from "@/components/vehicles/vehicle-form";
import { FUEL_LABELS, type Vehicle, type VehicleStatus } from "@/lib/types/vehicle";

export default function VehiclesPage() {
  const { accessToken } = useAuth();
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<VehicleStatus | "">("");
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    try {
      const data = await vehiclesApi.list(
        {
          page,
          page_size: 20,
          search: search || undefined,
          status: statusFilter || undefined,
        },
        accessToken
      );
      setVehicles(data.items);
      setTotal(data.total);
      setPages(data.pages);
    } finally {
      setLoading(false);
    }
  }, [accessToken, page, search, statusFilter]);

  useEffect(() => {
    load();
  }, [load]);

  // Reset pagina la schimbarea filtrelor
  useEffect(() => {
    setPage(1);
  }, [search, statusFilter]);

  return (
    <div className="p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Vehicule</h1>
          <p className="text-sm text-gray-500 mt-0.5">{total} vehicule în flotă</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          Vehicul nou
        </button>
      </div>

      {/* Filtre */}
      <div className="flex gap-3 mb-6">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Caută după număr, marcă, model..."
          className="flex-1 max-w-sm px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value as VehicleStatus | "")}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">Toate statusurile</option>
          <option value="active">Activ</option>
          <option value="in_repair">În reparație</option>
          <option value="retired">Retras</option>
        </select>
      </div>

      {/* Tabel */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-12 text-center text-gray-400 text-sm">Se încarcă...</div>
        ) : vehicles.length === 0 ? (
          <div className="p-12 text-center">
            <p className="text-gray-400 text-sm">Niciun vehicul găsit.</p>
            <button
              onClick={() => setShowForm(true)}
              className="mt-3 text-blue-600 text-sm hover:underline"
            >
              Adaugă primul vehicul
            </button>
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Nr. înmatriculare</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Marcă / Model</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">An</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Combustibil</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Kilometraj</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Status</th>
                <th className="w-12" />
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {vehicles.map((v) => (
                <tr key={v.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 font-mono font-medium text-gray-900">
                    {v.plate_number}
                  </td>
                  <td className="px-4 py-3 text-gray-700">
                    {v.make} {v.model}
                  </td>
                  <td className="px-4 py-3 text-gray-600">{v.year}</td>
                  <td className="px-4 py-3 text-gray-600">{FUEL_LABELS[v.fuel_type]}</td>
                  <td className="px-4 py-3 text-gray-600">
                    {v.current_km.toLocaleString("ro-RO")} km
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={v.status} />
                  </td>
                  <td className="px-4 py-3">
                    <Link
                      href={`/dashboard/vehicles/${v.id}`}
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

      {showForm && (
        <VehicleForm onClose={() => setShowForm(false)} onCreated={load} />
      )}
    </div>
  );
}
