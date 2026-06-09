"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { vehiclesApi } from "@/lib/api/vehicles";
import { useAuth } from "@/hooks/use-auth";
import { ApiError } from "@/lib/api-client";
import type { FuelType, VehicleCreate, VehicleStatus } from "@/lib/types/vehicle";

const CURRENT_YEAR = new Date().getFullYear();

interface Props {
  onClose: () => void;
  onCreated: () => void;
}

export function VehicleForm({ onClose, onCreated }: Props) {
  const { accessToken } = useAuth();
  const [form, setForm] = useState<VehicleCreate>({
    plate_number: "",
    make: "",
    model: "",
    year: CURRENT_YEAR,
    fuel_type: "diesel",
    status: "active",
    current_km: 0,
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const set = (field: keyof VehicleCreate, value: unknown) =>
    setForm((f) => ({ ...f, [field]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await vehiclesApi.create(form, accessToken ?? undefined);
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
          <h2 className="text-lg font-semibold text-gray-900">Vehicul nou</h2>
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

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Nr. înmatriculare <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                value={form.plate_number}
                onChange={(e) => set("plate_number", e.target.value)}
                required
                placeholder="B 123 ABC"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">VIN</label>
              <input
                type="text"
                value={form.vin ?? ""}
                onChange={(e) => set("vin", e.target.value || undefined)}
                maxLength={17}
                placeholder="Opțional"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Marcă <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                value={form.make}
                onChange={(e) => set("make", e.target.value)}
                required
                placeholder="Dacia"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Model <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                value={form.model}
                onChange={(e) => set("model", e.target.value)}
                required
                placeholder="Logan"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                An fabricație <span className="text-red-500">*</span>
              </label>
              <input
                type="number"
                value={form.year}
                onChange={(e) => set("year", parseInt(e.target.value))}
                required
                min={1900}
                max={CURRENT_YEAR + 1}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Culoare</label>
              <input
                type="text"
                value={form.color ?? ""}
                onChange={(e) => set("color", e.target.value || undefined)}
                placeholder="Alb"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Combustibil</label>
              <select
                value={form.fuel_type}
                onChange={(e) => set("fuel_type", e.target.value as FuelType)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="diesel">Motorină</option>
                <option value="gasoline">Benzină</option>
                <option value="electric">Electric</option>
                <option value="hybrid">Hibrid</option>
                <option value="lpg">GPL</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Status</label>
              <select
                value={form.status}
                onChange={(e) => set("status", e.target.value as VehicleStatus)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="active">Activ</option>
                <option value="in_repair">În reparație</option>
                <option value="retired">Retras</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Kilometraj curent
            </label>
            <input
              type="number"
              value={form.current_km}
              onChange={(e) => set("current_km", parseInt(e.target.value) || 0)}
              min={0}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Dată achiziție
              </label>
              <input
                type="date"
                value={form.purchase_date ?? ""}
                onChange={(e) => set("purchase_date", e.target.value || undefined)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Preț achiziție (RON)
              </label>
              <input
                type="number"
                value={form.purchase_price ?? ""}
                onChange={(e) =>
                  set("purchase_price", e.target.value ? parseFloat(e.target.value) : undefined)
                }
                min={0}
                placeholder="0"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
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
              {loading ? "Se salvează..." : "Salvează vehiculul"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
