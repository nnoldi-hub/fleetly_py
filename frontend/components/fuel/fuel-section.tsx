"use client";

import { useCallback, useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import { fuelApi } from "@/lib/api/fuel";
import { useAuth } from "@/hooks/use-auth";
import { ApiError } from "@/lib/api-client";
import { FUEL_TYPE_LABELS, type FuelEntry, type FuelEntryCreate, type FuelStatsResponse } from "@/lib/types/fuel";

interface Props {
  vehicleId: string;
  fuelType?: string; // tipul combustibilului din vehicul (prefill)
}

const EMPTY_FORM: FuelEntryCreate = {
  entry_date: new Date().toISOString().split("T")[0],
  liters: 0,
  cost_per_liter: 0,
  km_at_entry: 0,
  fuel_type: "diesel",
};

export function FuelSection({ vehicleId, fuelType }: Props) {
  const { accessToken } = useAuth();
  const [entries, setEntries] = useState<FuelEntry[]>([]);
  const [stats, setStats] = useState<FuelStatsResponse | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState<FuelEntryCreate>({ ...EMPTY_FORM, fuel_type: fuelType ?? "diesel" });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    try {
      const [listData, statsData] = await Promise.all([
        fuelApi.list(vehicleId, accessToken),
        fuelApi.stats(vehicleId, accessToken),
      ]);
      setEntries(listData.items);
      setStats(statsData);
    } finally {
      setLoading(false);
    }
  }, [accessToken, vehicleId]);

  useEffect(() => { load(); }, [load]);

  const set = (field: keyof FuelEntryCreate, value: unknown) =>
    setForm((f) => ({ ...f, [field]: value }));

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      await fuelApi.add(vehicleId, form, accessToken ?? undefined);
      setShowForm(false);
      setForm({ ...EMPTY_FORM, fuel_type: fuelType ?? "diesel" });
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la salvare");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Ștergi această alimentare?")) return;
    await fuelApi.delete(vehicleId, id, accessToken ?? undefined);
    await load();
  };

  const chartData = stats?.monthly.map((m) => ({
    luna: m.month.slice(5), // "06"
    "Cost (RON)": m.total_cost,
    "Litri": m.total_liters,
  })) ?? [];

  return (
    <div className="mt-6 space-y-4">
      {/* Carduri statistici */}
      {stats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {[
            { label: "Alimentări total", value: String(stats.total_entries) },
            { label: "Cost luna curentă", value: `${stats.current_month_cost.toLocaleString("ro-RO")} RON` },
            { label: "Litri luna curentă", value: `${stats.current_month_liters.toLocaleString("ro-RO")} L` },
            {
              label: "Consum mediu",
              value: stats.avg_consumption_per_100km
                ? `${stats.avg_consumption_per_100km} L/100km`
                : "—",
            },
          ].map((card) => (
            <div key={card.label} className="bg-white rounded-xl border border-gray-200 p-4 shadow-sm">
              <p className="text-xs text-gray-500">{card.label}</p>
              <p className="text-lg font-bold text-gray-900 mt-1">{card.value}</p>
            </div>
          ))}
        </div>
      )}

      {/* Grafic lunar */}
      {chartData.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">Evoluție lunară</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={chartData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="luna" tick={{ fontSize: 11 }} />
              <YAxis yAxisId="cost" orientation="left" tick={{ fontSize: 11 }} unit=" RON" width={70} />
              <YAxis yAxisId="liters" orientation="right" tick={{ fontSize: 11 }} unit=" L" width={50} />
              <Tooltip />
              <Legend />
              <Bar yAxisId="cost" dataKey="Cost (RON)" fill="#3b82f6" radius={[3, 3, 0, 0]} />
              <Bar yAxisId="liters" dataKey="Litri" fill="#93c5fd" radius={[3, 3, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Tabel + formular */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="flex items-center justify-between px-6 py-4 border-b bg-gray-50">
          <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Alimentări</h3>
          <button
            onClick={() => setShowForm((v) => !v)}
            className="text-sm text-blue-600 hover:underline font-medium"
          >
            {showForm ? "Anulează" : "+ Alimentare nouă"}
          </button>
        </div>

        {showForm && (
          <form onSubmit={handleAdd} className="px-6 py-4 border-b bg-blue-50 space-y-3">
            {error && <p className="text-red-600 text-sm">{error}</p>}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Dată *</label>
                <input type="date" value={form.entry_date}
                  onChange={(e) => set("entry_date", e.target.value)} required
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Litri *</label>
                <input type="number" step="0.01" min="0.01" value={form.liters || ""}
                  onChange={(e) => set("liters", parseFloat(e.target.value) || 0)} required
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Preț/litru (RON) *</label>
                <input type="number" step="0.001" min="0.001" value={form.cost_per_liter || ""}
                  onChange={(e) => set("cost_per_liter", parseFloat(e.target.value) || 0)} required
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Km la alimentare *</label>
                <input type="number" min="0" value={form.km_at_entry || ""}
                  onChange={(e) => set("km_at_entry", parseInt(e.target.value) || 0)} required
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Combustibil</label>
                <select value={form.fuel_type} onChange={(e) => set("fuel_type", e.target.value)}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500">
                  {Object.entries(FUEL_TYPE_LABELS).map(([k, v]) => (
                    <option key={k} value={k}>{v}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Stație</label>
                <input type="text" value={form.station ?? ""}
                  onChange={(e) => set("station", e.target.value || undefined)}
                  placeholder="OMV, Petrom..."
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
            </div>
            <div className="flex items-center gap-3">
              {form.liters > 0 && form.cost_per_liter > 0 && (
                <p className="text-sm text-gray-600">
                  Total: <strong>{(form.liters * form.cost_per_liter).toFixed(2)} RON</strong>
                </p>
              )}
              <button type="submit" disabled={saving}
                className="ml-auto px-4 py-2 bg-blue-600 text-white rounded text-sm font-medium hover:bg-blue-700 disabled:opacity-50">
                {saving ? "Se salvează..." : "Salvează"}
              </button>
            </div>
          </form>
        )}

        {loading ? (
          <div className="p-8 text-center text-gray-400 text-sm">Se încarcă...</div>
        ) : entries.length === 0 ? (
          <div className="p-8 text-center text-gray-400 text-sm">Nicio alimentare înregistrată.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="text-left px-4 py-2.5 font-medium text-gray-600">Dată</th>
                  <th className="text-right px-4 py-2.5 font-medium text-gray-600">Km</th>
                  <th className="text-right px-4 py-2.5 font-medium text-gray-600">Litri</th>
                  <th className="text-right px-4 py-2.5 font-medium text-gray-600">Preț/L</th>
                  <th className="text-right px-4 py-2.5 font-medium text-gray-600">Total</th>
                  <th className="text-right px-4 py-2.5 font-medium text-gray-600">Consum</th>
                  <th className="text-left px-4 py-2.5 font-medium text-gray-600">Stație</th>
                  <th className="w-10" />
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {entries.map((e) => (
                  <tr key={e.id} className="hover:bg-gray-50">
                    <td className="px-4 py-2.5 text-gray-700">
                      {new Date(e.entry_date).toLocaleDateString("ro-RO")}
                    </td>
                    <td className="px-4 py-2.5 text-right text-gray-700">
                      {e.km_at_entry.toLocaleString("ro-RO")}
                    </td>
                    <td className="px-4 py-2.5 text-right text-gray-700">{e.liters} L</td>
                    <td className="px-4 py-2.5 text-right text-gray-500">{e.cost_per_liter} RON</td>
                    <td className="px-4 py-2.5 text-right font-medium text-gray-900">
                      {e.total_cost.toLocaleString("ro-RO", { minimumFractionDigits: 2 })} RON
                    </td>
                    <td className="px-4 py-2.5 text-right text-gray-500">
                      {e.consumption_per_100km != null
                        ? `${e.consumption_per_100km} L/100km`
                        : "—"}
                    </td>
                    <td className="px-4 py-2.5 text-gray-500">{e.station ?? "—"}</td>
                    <td className="px-4 py-2.5">
                      <button onClick={() => handleDelete(e.id)}
                        className="text-xs text-red-400 hover:text-red-600">
                        ×
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
