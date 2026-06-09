"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { incidentsApi } from "@/lib/api/incidents";
import { useAuth } from "@/hooks/use-auth";
import { IncidentStatusBadge } from "@/components/ui/incident-status-badge";
import { ApiError } from "@/lib/api-client";
import {
  INCIDENT_STATUS_LABELS,
  INCIDENT_TYPE_LABELS,
  type Incident,
  type IncidentStatus,
} from "@/lib/types/incident";

const STATUSES: IncidentStatus[] = ["open", "investigating", "resolved"];

export default function IncidentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { accessToken, user } = useAuth();
  const [incident, setIncident] = useState<Incident | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [editing, setEditing] = useState(false);
  const [editForm, setEditForm] = useState({ status: "", final_cost: "", resolution_notes: "" });

  const id = params.id as string;
  const canEdit = user?.role === "admin" || user?.role === "manager";

  useEffect(() => {
    if (!accessToken) return;
    incidentsApi
      .get(id, accessToken)
      .then((inc) => {
        setIncident(inc);
        setEditForm({
          status: inc.status,
          final_cost: inc.final_cost != null ? String(inc.final_cost) : "",
          resolution_notes: inc.resolution_notes ?? "",
        });
      })
      .catch(() => setError("Incidentul nu a fost găsit"))
      .finally(() => setLoading(false));
  }, [id, accessToken]);

  const handleUpdate = async () => {
    if (!accessToken || !incident) return;
    try {
      const updated = await incidentsApi.update(
        id,
        {
          status: editForm.status,
          final_cost: editForm.final_cost ? parseFloat(editForm.final_cost) : undefined,
          resolution_notes: editForm.resolution_notes || undefined,
        },
        accessToken
      );
      setIncident(updated);
      setEditing(false);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la salvare");
    }
  };

  const handleDelete = async () => {
    if (!confirm("Ești sigur că vrei să ștergi acest incident?")) return;
    try {
      await incidentsApi.delete(id, accessToken ?? undefined);
      router.push("/dashboard/incidents");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la ștergere");
    }
  };

  if (loading) return <div className="p-8 text-center text-gray-400 text-sm">Se încarcă...</div>;

  if (error || !incident) {
    return (
      <div className="p-8 text-center">
        <p className="text-gray-500">{error || "Incident negăsit"}</p>
        <Link href="/dashboard/incidents" className="text-blue-600 text-sm mt-3 inline-block hover:underline">
          ← Înapoi la incidente
        </Link>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-2xl">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-500 mb-6">
        <Link href="/dashboard/incidents" className="hover:text-gray-700">Incidente</Link>
        <span>/</span>
        <span className="text-gray-900 font-medium">
          {INCIDENT_TYPE_LABELS[incident.incident_type]}
        </span>
      </div>

      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {INCIDENT_TYPE_LABELS[incident.incident_type]}
          </h1>
          <div className="flex items-center gap-3 mt-2">
            <span className="text-sm text-gray-500">
              {new Date(incident.incident_date).toLocaleDateString("ro-RO")}
            </span>
            <IncidentStatusBadge status={incident.status} />
          </div>
        </div>
        {canEdit && (
          <div className="flex gap-2">
            <button onClick={() => setEditing((v) => !v)}
              className="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors">
              {editing ? "Anulează" : "Actualizează"}
            </button>
            <button onClick={handleDelete}
              className="px-4 py-2 bg-red-50 text-red-600 border border-red-200 rounded-lg text-sm font-medium hover:bg-red-100 transition-colors">
              Șterge
            </button>
          </div>
        )}
      </div>

      {/* Formular editare status */}
      {editing && (
        <div className="bg-blue-50 border border-blue-200 rounded-xl p-4 mb-4 space-y-3">
          <h3 className="text-sm font-semibold text-blue-900">Actualizare incident</h3>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Status</label>
              <select value={editForm.status}
                onChange={(e) => setEditForm((f) => ({ ...f, status: e.target.value }))}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500">
                {STATUSES.map((s) => (
                  <option key={s} value={s}>{INCIDENT_STATUS_LABELS[s]}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Cost final (RON)</label>
              <input type="number" min="0" step="0.01" value={editForm.final_cost}
                onChange={(e) => setEditForm((f) => ({ ...f, final_cost: e.target.value }))}
                placeholder="0.00"
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Note rezolvare</label>
            <textarea value={editForm.resolution_notes}
              onChange={(e) => setEditForm((f) => ({ ...f, resolution_notes: e.target.value }))}
              rows={2} placeholder="Detalii despre cum s-a rezolvat incidentul..."
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 resize-none" />
          </div>
          <div className="flex justify-end">
            <button onClick={handleUpdate}
              className="px-4 py-2 bg-blue-600 text-white rounded text-sm font-medium hover:bg-blue-700">
              Salvează modificările
            </button>
          </div>
        </div>
      )}

      {/* Detalii */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b bg-gray-50">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Detalii incident</h2>
        </div>
        <dl className="divide-y divide-gray-100">
          {[
            { label: "Tip", value: INCIDENT_TYPE_LABELS[incident.incident_type] },
            { label: "Dată", value: new Date(incident.incident_date).toLocaleDateString("ro-RO") },
            { label: "Locație", value: incident.location ?? "—" },
            { label: "Cost estimat", value: incident.estimated_cost != null ? `${incident.estimated_cost.toLocaleString("ro-RO")} RON` : "—" },
            { label: "Cost final", value: incident.final_cost != null ? `${incident.final_cost.toLocaleString("ro-RO")} RON` : "—" },
          ].map(({ label, value }) => (
            <div key={label} className="grid grid-cols-2 px-6 py-3">
              <dt className="text-sm text-gray-500">{label}</dt>
              <dd className="text-sm font-medium text-gray-900">{value}</dd>
            </div>
          ))}
          <div className="px-6 py-3">
            <dt className="text-sm text-gray-500 mb-1">Descriere</dt>
            <dd className="text-sm text-gray-900">{incident.description}</dd>
          </div>
          {incident.resolution_notes && (
            <div className="px-6 py-3">
              <dt className="text-sm text-gray-500 mb-1">Note rezolvare</dt>
              <dd className="text-sm text-gray-900">{incident.resolution_notes}</dd>
            </div>
          )}
          {incident.file_name && (
            <div className="grid grid-cols-2 px-6 py-3">
              <dt className="text-sm text-gray-500">Fișier atașat</dt>
              <dd className="text-sm text-blue-600">{incident.file_name}</dd>
            </div>
          )}
          <div className="grid grid-cols-2 px-6 py-3">
            <dt className="text-sm text-gray-500">Vehicul</dt>
            <dd className="text-sm">
              <Link href={`/dashboard/vehicles/${incident.vehicle_id}`}
                className="text-blue-600 hover:underline">
                Vezi vehiculul →
              </Link>
            </dd>
          </div>
        </dl>
      </div>
    </div>
  );
}
