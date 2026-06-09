"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { incidentsApi } from "@/lib/api/incidents";
import { useAuth } from "@/hooks/use-auth";
import { IncidentStatusBadge } from "@/components/ui/incident-status-badge";
import { IncidentForm } from "@/components/incidents/incident-form";
import {
  INCIDENT_TYPE_LABELS,
  type Incident,
  type IncidentStatus,
} from "@/lib/types/incident";

export default function IncidentsPage() {
  const { accessToken } = useAuth();
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<IncidentStatus | "">("");
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    try {
      const data = await incidentsApi.list(
        { page, search: search || undefined, status: statusFilter || undefined },
        accessToken
      );
      setIncidents(data.items);
      setTotal(data.total);
      setPages(data.pages);
    } finally {
      setLoading(false);
    }
  }, [accessToken, page, search, statusFilter]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => { setPage(1); }, [search, statusFilter]);

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Incidente</h1>
          <p className="text-sm text-gray-500 mt-0.5">{total} incidente înregistrate</p>
        </div>
        <button onClick={() => setShowForm(true)}
          className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          Incident nou
        </button>
      </div>

      {/* Filtre */}
      <div className="flex gap-3 mb-6">
        <input type="text" value={search} onChange={(e) => setSearch(e.target.value)}
          placeholder="Caută după descriere sau locație..."
          className="flex-1 max-w-sm px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value as IncidentStatus | "")}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
          <option value="">Toate statusurile</option>
          <option value="open">Deschis</option>
          <option value="investigating">În investigație</option>
          <option value="resolved">Rezolvat</option>
        </select>
      </div>

      {/* Tabel */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-12 text-center text-gray-400 text-sm">Se încarcă...</div>
        ) : incidents.length === 0 ? (
          <div className="p-12 text-center">
            <p className="text-gray-400 text-sm">Niciun incident găsit.</p>
            <button onClick={() => setShowForm(true)} className="mt-3 text-blue-600 text-sm hover:underline">
              Raportează primul incident
            </button>
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Dată</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Tip</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Descriere</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Locație</th>
                <th className="text-right px-4 py-3 font-medium text-gray-600">Cost estimat</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Status</th>
                <th className="w-16" />
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {incidents.map((inc) => (
                <tr key={inc.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 text-gray-700 whitespace-nowrap">
                    {new Date(inc.incident_date).toLocaleDateString("ro-RO")}
                  </td>
                  <td className="px-4 py-3 text-gray-700">
                    {INCIDENT_TYPE_LABELS[inc.incident_type]}
                  </td>
                  <td className="px-4 py-3 text-gray-600 max-w-xs truncate">
                    {inc.description}
                  </td>
                  <td className="px-4 py-3 text-gray-500">{inc.location ?? "—"}</td>
                  <td className="px-4 py-3 text-right text-gray-700">
                    {inc.estimated_cost != null
                      ? `${inc.estimated_cost.toLocaleString("ro-RO")} RON`
                      : "—"}
                  </td>
                  <td className="px-4 py-3">
                    <IncidentStatusBadge status={inc.status} />
                  </td>
                  <td className="px-4 py-3">
                    <Link href={`/dashboard/incidents/${inc.id}`}
                      className="text-blue-600 hover:text-blue-700 font-medium text-sm">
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
          <button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}
            className="px-3 py-1.5 border border-gray-300 rounded text-sm disabled:opacity-40 hover:bg-gray-50">
            ← Anterior
          </button>
          <span className="text-sm text-gray-600">Pagina {page} din {pages}</span>
          <button onClick={() => setPage((p) => Math.min(pages, p + 1))} disabled={page === pages}
            className="px-3 py-1.5 border border-gray-300 rounded text-sm disabled:opacity-40 hover:bg-gray-50">
            Următor →
          </button>
        </div>
      )}

      {showForm && <IncidentForm onClose={() => setShowForm(false)} onCreated={load} />}
    </div>
  );
}
