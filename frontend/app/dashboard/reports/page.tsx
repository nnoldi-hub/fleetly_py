"use client";

import { useEffect, useState } from "react";
import { vehiclesApi } from "@/lib/api/vehicles";
import { useAuth } from "@/hooks/use-auth";
import { reportsApi } from "@/lib/api/dashboard";
import type { Vehicle } from "@/lib/types/vehicle";

export default function ReportsPage() {
  const { accessToken } = useAuth();
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [loading, setLoading] = useState(true);
  const [periodFrom, setPeriodFrom] = useState("");
  const [periodTo, setPeriodTo] = useState("");

  useEffect(() => {
    if (!accessToken) return;
    vehiclesApi
      .list({ page_size: 100 }, accessToken)
      .then((r) => setVehicles(r.items))
      .finally(() => setLoading(false));
  }, [accessToken]);

  const openPdf = (url: string) => window.open(url, "_blank");

  return (
    <div className="p-8 max-w-3xl">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Rapoarte</h1>
        <p className="text-gray-500 mt-1 text-sm">Generează și descarcă rapoarte PDF sau CSV</p>
      </div>

      {/* Raport flotă */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden mb-6">
        <div className="px-6 py-4 border-b bg-gray-50">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
            Raport flotă (PDF)
          </h2>
          <p className="text-xs text-gray-500 mt-0.5">
            Raport complet cu toate vehiculele, costuri și statistici
          </p>
        </div>
        <div className="px-6 py-4 space-y-3">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">
                Dată început (opțional)
              </label>
              <input
                type="date"
                value={periodFrom}
                onChange={(e) => setPeriodFrom(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">
                Dată sfârșit (opțional)
              </label>
              <input
                type="date"
                value={periodTo}
                onChange={(e) => setPeriodTo(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
          <button
            onClick={() => openPdf(reportsApi.fleetPdfUrl(periodFrom || undefined, periodTo || undefined))}
            className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Descarcă raport flotă PDF
          </button>
        </div>
      </div>

      {/* Rapoarte per vehicul */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b bg-gray-50">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
            Rapoarte per vehicul
          </h2>
          <p className="text-xs text-gray-500 mt-0.5">
            Raport PDF detaliat și export CSV alimentări pentru fiecare vehicul
          </p>
        </div>

        {loading ? (
          <div className="p-8 text-center text-gray-400 text-sm">Se încarcă vehiculele...</div>
        ) : vehicles.length === 0 ? (
          <div className="p-8 text-center text-gray-400 text-sm">
            Niciun vehicul în flotă.
          </div>
        ) : (
          <ul className="divide-y divide-gray-100">
            {vehicles.map((v) => (
              <li key={v.id} className="flex items-center justify-between px-6 py-4">
                <div>
                  <p className="text-sm font-medium text-gray-900 font-mono">{v.plate_number}</p>
                  <p className="text-xs text-gray-500">
                    {v.make} {v.model} · {v.year} · {v.current_km.toLocaleString("ro-RO")} km
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <button
                    onClick={() => openPdf(reportsApi.fuelCsvUrl(v.id))}
                    className="text-xs text-gray-600 border border-gray-300 rounded px-3 py-1.5 hover:bg-gray-50 transition-colors"
                  >
                    CSV alimentări
                  </button>
                  <button
                    onClick={() => openPdf(reportsApi.vehiclePdfUrl(v.id))}
                    className="text-xs text-blue-600 border border-blue-300 rounded px-3 py-1.5 hover:bg-blue-50 transition-colors font-medium"
                  >
                    PDF complet
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
