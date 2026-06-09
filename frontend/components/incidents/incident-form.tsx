"use client";

import { useEffect, useRef, useState } from "react";
import { incidentsApi } from "@/lib/api/incidents";
import { vehiclesApi } from "@/lib/api/vehicles";
import { useAuth } from "@/hooks/use-auth";
import { ApiError } from "@/lib/api-client";
import type { IncidentType } from "@/lib/types/incident";
import type { Vehicle } from "@/lib/types/vehicle";
import { INCIDENT_TYPE_LABELS } from "@/lib/types/incident";

const INCIDENT_TYPES: IncidentType[] = [
  "accident", "theft", "vandalism", "breakdown", "traffic_fine", "other",
];

interface Props {
  onClose: () => void;
  onCreated: () => void;
  prefillVehicleId?: string;
}

export function IncidentForm({ onClose, onCreated, prefillVehicleId }: Props) {
  const { accessToken } = useAuth();
  const fileRef = useRef<HTMLInputElement>(null);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    vehicle_id: prefillVehicleId ?? "",
    incident_type: "accident" as IncidentType,
    incident_date: new Date().toISOString().split("T")[0],
    description: "",
    location: "",
    estimated_cost: "",
  });

  useEffect(() => {
    if (!accessToken) return;
    vehiclesApi
      .list({ page_size: 100 }, accessToken)
      .then((r) => setVehicles(r.items))
      .catch(() => {});
  }, [accessToken]);

  const set = (field: string, value: string) =>
    setForm((f) => ({ ...f, [field]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append("vehicle_id", form.vehicle_id);
      fd.append("incident_type", form.incident_type);
      fd.append("incident_date", form.incident_date);
      fd.append("description", form.description);
      if (form.location) fd.append("location", form.location);
      if (form.estimated_cost) fd.append("estimated_cost", form.estimated_cost);
      const file = fileRef.current?.files?.[0];
      if (file) fd.append("file", file);

      await incidentsApi.create(fd, accessToken ?? undefined);
      onCreated();
      onClose();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la salvare");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg overflow-y-auto max-h-[90vh]">
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-lg font-semibold text-gray-900">Incident nou</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {error && (
            <div className="bg-red-50 text-red-700 text-sm px-4 py-3 rounded-lg">{error}</div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Vehicul <span className="text-red-500">*</span>
            </label>
            <select value={form.vehicle_id} onChange={(e) => set("vehicle_id", e.target.value)}
              required className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="">— Selectează vehicul —</option>
              {vehicles.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.plate_number} — {v.make} {v.model}
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Tip incident <span className="text-red-500">*</span>
              </label>
              <select value={form.incident_type}
                onChange={(e) => set("incident_type", e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
                {INCIDENT_TYPES.map((t) => (
                  <option key={t} value={t}>{INCIDENT_TYPE_LABELS[t]}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Dată <span className="text-red-500">*</span>
              </label>
              <input type="date" value={form.incident_date}
                onChange={(e) => set("incident_date", e.target.value)} required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Descriere <span className="text-red-500">*</span>
            </label>
            <textarea value={form.description} onChange={(e) => set("description", e.target.value)}
              required rows={3} placeholder="Descriere detaliată a incidentului..."
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none" />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">Locație</label>
            <input type="text" value={form.location} onChange={(e) => set("location", e.target.value)}
              placeholder="Adresa sau locația incidentului"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Cost estimat (RON)
            </label>
            <input type="number" min="0" step="0.01" value={form.estimated_cost}
              onChange={(e) => set("estimated_cost", e.target.value)}
              placeholder="0.00"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Foto / Document{" "}
              <span className="text-xs text-gray-400 font-normal">(PDF, JPG, PNG — max 10 MB)</span>
            </label>
            <input ref={fileRef} type="file" accept=".pdf,.jpg,.jpeg,.png,.webp"
              className="w-full text-sm text-gray-600 file:mr-3 file:py-1 file:px-3 file:rounded file:border-0 file:text-sm file:font-medium file:bg-blue-100 file:text-blue-700 hover:file:bg-blue-200" />
          </div>

          <div className="flex gap-3 pt-2">
            <button type="button" onClick={onClose}
              className="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors">
              Anulează
            </button>
            <button type="submit" disabled={loading}
              className="flex-1 px-4 py-2.5 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors disabled:opacity-50">
              {loading ? "Se salvează..." : "Raportează incidentul"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
