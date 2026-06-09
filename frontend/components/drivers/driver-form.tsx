"use client";

import { useEffect, useState } from "react";
import { driversApi } from "@/lib/api/drivers";
import { vehiclesApi } from "@/lib/api/vehicles";
import { useAuth } from "@/hooks/use-auth";
import { ApiError } from "@/lib/api-client";
import { LICENSE_CATEGORIES, type DriverCreate, type LicenseCategory } from "@/lib/types/driver";
import type { Vehicle } from "@/lib/types/vehicle";

interface Props {
  onClose: () => void;
  onSaved: () => void;
}

export function DriverForm({ onClose, onSaved }: Props) {
  const { accessToken } = useAuth();
  const [form, setForm] = useState<DriverCreate>({ full_name: "" });
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!accessToken) return;
    vehiclesApi
      .list({ page_size: 100, status: "active" }, accessToken)
      .then((r) => setVehicles(r.items))
      .catch(() => {});
  }, [accessToken]);

  const set = (field: keyof DriverCreate, value: unknown) =>
    setForm((f) => ({ ...f, [field]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    // Construim payload-ul fără câmpurile goale
    const payload: DriverCreate = { full_name: form.full_name };
    if (form.email) payload.email = form.email;
    if (form.phone) payload.phone = form.phone;
    if (form.cnp) payload.cnp = form.cnp;
    if (form.license_number) payload.license_number = form.license_number;
    if (form.license_category) payload.license_category = form.license_category;
    if (form.license_expiry) payload.license_expiry = form.license_expiry;
    if (form.assigned_vehicle_id) payload.assigned_vehicle_id = form.assigned_vehicle_id;

    try {
      await driversApi.create(payload, accessToken ?? undefined);
      onSaved();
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
          <h2 className="text-lg font-semibold text-gray-900">Șofer nou</h2>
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
              Nume complet <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={form.full_name}
              onChange={(e) => set("full_name", e.target.value)}
              required
              placeholder="Ion Popescu"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Email</label>
              <input
                type="email"
                value={form.email ?? ""}
                onChange={(e) => set("email", e.target.value || undefined)}
                placeholder="ion@exemplu.ro"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Telefon</label>
              <input
                type="tel"
                value={form.phone ?? ""}
                onChange={(e) => set("phone", e.target.value || undefined)}
                placeholder="0722 000 000"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              CNP{" "}
              <span className="text-xs text-gray-400 font-normal">(stocat criptat)</span>
            </label>
            <input
              type="text"
              value={form.cnp ?? ""}
              onChange={(e) => set("cnp", e.target.value || undefined)}
              maxLength={13}
              placeholder="13 cifre"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 font-mono"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Nr. permis</label>
              <input
                type="text"
                value={form.license_number ?? ""}
                onChange={(e) => set("license_number", e.target.value || undefined)}
                placeholder="RO123456"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Categorie</label>
              <select
                value={form.license_category ?? ""}
                onChange={(e) =>
                  set("license_category", (e.target.value as LicenseCategory) || undefined)
                }
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">— Selectează —</option>
                {LICENSE_CATEGORIES.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Dată expirare permis
            </label>
            <input
              type="date"
              value={form.license_expiry ?? ""}
              onChange={(e) => set("license_expiry", e.target.value || undefined)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Vehicul alocat
            </label>
            <select
              value={form.assigned_vehicle_id ?? ""}
              onChange={(e) => set("assigned_vehicle_id", e.target.value || undefined)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">— Niciun vehicul —</option>
              {vehicles.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.plate_number} — {v.make} {v.model}
                </option>
              ))}
            </select>
          </div>

          <div className="flex gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors"
            >
              Anulează
            </button>
            <button
              type="submit"
              disabled={loading}
              className="flex-1 px-4 py-2.5 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              {loading ? "Se salvează..." : "Salvează șoferul"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
