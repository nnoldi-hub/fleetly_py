"use client";

import { useCallback, useEffect, useState } from "react";
import { maintenanceApi } from "@/lib/api/maintenance";
import { useAuth } from "@/hooks/use-auth";
import { ApiError } from "@/lib/api-client";
import {
  MAINTENANCE_TYPE_LABELS,
  type MaintenanceCreate,
  type MaintenanceRecord,
  type MaintenanceType,
  type NextMaintenance,
} from "@/lib/types/maintenance";

interface Props {
  vehicleId: string;
  currentKm: number;
}

const MAINT_TYPES: MaintenanceType[] = [
  "oil_change", "tires", "brakes", "timing_belt", "filters", "battery", "inspection", "other",
];

export function MaintenanceSection({ vehicleId, currentKm }: Props) {
  const { accessToken } = useAuth();
  const [records, setRecords] = useState<MaintenanceRecord[]>([]);
  const [nextItems, setNextItems] = useState<NextMaintenance[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState<MaintenanceCreate>({
    maintenance_type: "oil_change",
    performed_date: new Date().toISOString().split("T")[0],
    km_at_maintenance: currentKm,
  });

  const load = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    try {
      const [listData, nextData] = await Promise.all([
        maintenanceApi.list(vehicleId, accessToken),
        maintenanceApi.next(vehicleId, accessToken),
      ]);
      setRecords(listData.items);
      setNextItems(nextData);
    } finally {
      setLoading(false);
    }
  }, [accessToken, vehicleId]);

  useEffect(() => { load(); }, [load]);

  const set = (field: keyof MaintenanceCreate, value: unknown) =>
    setForm((f) => ({ ...f, [field]: value }));

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      const payload: MaintenanceCreate = {
        maintenance_type: form.maintenance_type,
        performed_date: form.performed_date,
        km_at_maintenance: form.km_at_maintenance,
      };
      if (form.description) payload.description = form.description;
      if (form.next_date) payload.next_date = form.next_date;
      if (form.next_km) payload.next_km = form.next_km;
      if (form.cost) payload.cost = form.cost;
      if (form.service_name) payload.service_name = form.service_name;
      if (form.notes) payload.notes = form.notes;

      await maintenanceApi.add(vehicleId, payload, accessToken ?? undefined);
      setShowForm(false);
      setForm({ maintenance_type: "oil_change", performed_date: new Date().toISOString().split("T")[0], km_at_maintenance: currentKm });
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la salvare");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Ștergi această revizie?")) return;
    await maintenanceApi.delete(vehicleId, id, accessToken ?? undefined);
    await load();
  };

  return (
    <div className="mt-6 space-y-4">
      {/* Carduri revizie viitoare */}
      {nextItems.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
            Revizii planificate
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {nextItems.map((item) => {
              const isOverdue = item.overdue_km || item.overdue_date;
              const progress = item.next_km && item.last_km
                ? Math.min(100, Math.round(
                    ((currentKm - item.last_km) / (item.next_km - item.last_km)) * 100
                  ))
                : null;

              return (
                <div
                  key={item.maintenance_type}
                  className={`bg-white rounded-xl border p-4 shadow-sm ${
                    isOverdue ? "border-red-300 bg-red-50" : "border-gray-200"
                  }`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <p className="text-sm font-semibold text-gray-900">
                      {MAINTENANCE_TYPE_LABELS[item.maintenance_type]}
                    </p>
                    {isOverdue && (
                      <span className="text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded-full font-medium">
                        Depășit
                      </span>
                    )}
                  </div>

                  {item.next_km && (
                    <>
                      <p className="text-xs text-gray-500 mb-1">
                        {item.km_remaining !== null && item.km_remaining < 0
                          ? `Depășit cu ${Math.abs(item.km_remaining).toLocaleString("ro-RO")} km`
                          : `Rămân ${item.km_remaining?.toLocaleString("ro-RO")} km`}
                        {" "} · Planificat la {item.next_km.toLocaleString("ro-RO")} km
                      </p>
                      {progress !== null && (
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full transition-all ${
                              isOverdue ? "bg-red-500" : progress > 80 ? "bg-yellow-400" : "bg-blue-500"
                            }`}
                            style={{ width: `${Math.min(100, progress)}%` }}
                          />
                        </div>
                      )}
                    </>
                  )}

                  {item.next_date && (
                    <p className="text-xs text-gray-500 mt-1">
                      Dată planificată: {new Date(item.next_date).toLocaleDateString("ro-RO")}
                      {item.days_remaining !== null && (
                        <span className={item.days_remaining < 0 ? " text-red-600 font-medium" : ""}>
                          {item.days_remaining < 0
                            ? ` (${Math.abs(item.days_remaining)} zile întârziere)`
                            : ` (${item.days_remaining} zile rămase)`}
                        </span>
                      )}
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Timeline + formular */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="flex items-center justify-between px-6 py-4 border-b bg-gray-50">
          <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
            Istoric revizii
          </h3>
          <button
            onClick={() => setShowForm((v) => !v)}
            className="text-sm text-blue-600 hover:underline font-medium"
          >
            {showForm ? "Anulează" : "+ Revizie nouă"}
          </button>
        </div>

        {showForm && (
          <form onSubmit={handleAdd} className="px-6 py-4 border-b bg-blue-50 space-y-3">
            {error && <p className="text-red-600 text-sm">{error}</p>}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Tip revizie *</label>
                <select value={form.maintenance_type}
                  onChange={(e) => set("maintenance_type", e.target.value as MaintenanceType)}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500">
                  {MAINT_TYPES.map((t) => (
                    <option key={t} value={t}>{MAINTENANCE_TYPE_LABELS[t]}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Dată efectuată *</label>
                <input type="date" value={form.performed_date}
                  onChange={(e) => set("performed_date", e.target.value)} required
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Km la revizie *</label>
                <input type="number" min="0" value={form.km_at_maintenance || ""}
                  onChange={(e) => set("km_at_maintenance", parseInt(e.target.value) || 0)} required
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Km viitoare revizie</label>
                <input type="number" min="0" value={form.next_km ?? ""}
                  onChange={(e) => set("next_km", e.target.value ? parseInt(e.target.value) : undefined)}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Dată viitoare revizie</label>
                <input type="date" value={form.next_date ?? ""}
                  onChange={(e) => set("next_date", e.target.value || undefined)}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Cost (RON)</label>
                <input type="number" min="0" step="0.01" value={form.cost ?? ""}
                  onChange={(e) => set("cost", e.target.value ? parseFloat(e.target.value) : undefined)}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div className="col-span-2 sm:col-span-3">
                <label className="block text-xs font-medium text-gray-600 mb-1">Service</label>
                <input type="text" value={form.service_name ?? ""}
                  onChange={(e) => set("service_name", e.target.value || undefined)}
                  placeholder="Numele service-ului"
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
            </div>
            <div className="flex justify-end">
              <button type="submit" disabled={saving}
                className="px-4 py-2 bg-blue-600 text-white rounded text-sm font-medium hover:bg-blue-700 disabled:opacity-50">
                {saving ? "Se salvează..." : "Salvează revizia"}
              </button>
            </div>
          </form>
        )}

        {loading ? (
          <div className="p-8 text-center text-gray-400 text-sm">Se încarcă...</div>
        ) : records.length === 0 ? (
          <div className="p-8 text-center text-gray-400 text-sm">Nicio revizie înregistrată.</div>
        ) : (
          <ul className="divide-y divide-gray-100">
            {records.map((rec) => (
              <li key={rec.id} className={`px-6 py-4 flex items-start gap-4 ${rec.overdue ? "bg-red-50" : ""}`}>
                <div className="w-2 h-2 rounded-full bg-blue-400 mt-2 shrink-0" />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-sm font-medium text-gray-900">
                      {MAINTENANCE_TYPE_LABELS[rec.maintenance_type]}
                    </span>
                    {rec.overdue && (
                      <span className="text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded-full">Depășit</span>
                    )}
                    {rec.cost && (
                      <span className="text-xs text-gray-500">
                        {rec.cost.toLocaleString("ro-RO")} RON
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {new Date(rec.performed_date).toLocaleDateString("ro-RO")}
                    {" · "}{rec.km_at_maintenance.toLocaleString("ro-RO")} km
                    {rec.service_name && ` · ${rec.service_name}`}
                  </p>
                  {(rec.next_km || rec.next_date) && (
                    <p className="text-xs text-gray-400 mt-0.5">
                      Următoarea:{" "}
                      {rec.next_km && `la ${rec.next_km.toLocaleString("ro-RO")} km`}
                      {rec.next_km && rec.next_date && " sau "}
                      {rec.next_date && new Date(rec.next_date).toLocaleDateString("ro-RO")}
                    </p>
                  )}
                </div>
                <button onClick={() => handleDelete(rec.id)}
                  className="text-xs text-red-400 hover:text-red-600 shrink-0">
                  ×
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
