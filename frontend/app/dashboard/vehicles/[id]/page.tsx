"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { vehiclesApi } from "@/lib/api/vehicles";
import { useAuth } from "@/hooks/use-auth";
import { StatusBadge } from "@/components/ui/status-badge";
import { FUEL_LABELS, type Vehicle } from "@/lib/types/vehicle";
import { ApiError } from "@/lib/api-client";
import { DocumentsSection } from "@/components/documents/documents-section";
import { FuelSection } from "@/components/fuel/fuel-section";
import { MaintenanceSection } from "@/components/maintenance/maintenance-section";
import { reportsApi } from "@/lib/api/dashboard";

export default function VehicleDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { accessToken, user } = useAuth();
  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");

  const vehicleId = params.id as string;
  const canEdit = user?.role === "admin" || user?.role === "manager";

  useEffect(() => {
    if (!accessToken) return;
    vehiclesApi
      .get(vehicleId, accessToken)
      .then(setVehicle)
      .catch(() => setError("Vehiculul nu a fost găsit"))
      .finally(() => setLoading(false));
  }, [vehicleId, accessToken]);

  const handleDelete = async () => {
    if (!confirm("Ești sigur că vrei să ștergi acest vehicul?")) return;
    setDeleting(true);
    try {
      await vehiclesApi.delete(vehicleId, accessToken ?? undefined);
      router.push("/dashboard/vehicles");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la ștergere");
      setDeleting(false);
    }
  };

  if (loading) {
    return (
      <div className="p-8 text-center text-gray-400 text-sm">Se încarcă...</div>
    );
  }

  if (error || !vehicle) {
    return (
      <div className="p-8 text-center">
        <p className="text-gray-500">{error || "Vehicul negăsit"}</p>
        <Link href="/dashboard/vehicles" className="text-blue-600 text-sm mt-3 inline-block hover:underline">
          ← Înapoi la vehicule
        </Link>
      </div>
    );
  }

  const fields: { label: string; value: string }[] = [
    { label: "Nr. înmatriculare", value: vehicle.plate_number },
    { label: "VIN", value: vehicle.vin ?? "—" },
    { label: "Marcă", value: vehicle.make },
    { label: "Model", value: vehicle.model },
    { label: "An fabricație", value: String(vehicle.year) },
    { label: "Culoare", value: vehicle.color ?? "—" },
    { label: "Combustibil", value: FUEL_LABELS[vehicle.fuel_type] },
    { label: "Kilometraj curent", value: `${vehicle.current_km.toLocaleString("ro-RO")} km` },
    {
      label: "Dată achiziție",
      value: vehicle.purchase_date
        ? new Date(vehicle.purchase_date).toLocaleDateString("ro-RO")
        : "—",
    },
    {
      label: "Preț achiziție",
      value: vehicle.purchase_price
        ? `${vehicle.purchase_price.toLocaleString("ro-RO")} RON`
        : "—",
    },
  ];

  return (
    <div className="p-8 max-w-3xl">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-500 mb-6">
        <Link href="/dashboard/vehicles" className="hover:text-gray-700">
          Vehicule
        </Link>
        <span>/</span>
        <span className="text-gray-900 font-medium">{vehicle.plate_number}</span>
      </div>

      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {vehicle.make} {vehicle.model}
          </h1>
          <div className="flex items-center gap-3 mt-2">
            <span className="font-mono text-gray-600">{vehicle.plate_number}</span>
            <StatusBadge status={vehicle.status} />
          </div>
        </div>

        {canEdit && (
          <div className="flex gap-2">
            <button
              onClick={() => window.open(reportsApi.vehiclePdfUrl(vehicle.id), "_blank")}
              className="px-4 py-2 border border-blue-300 text-blue-600 rounded-lg text-sm font-medium hover:bg-blue-50 transition-colors"
            >
              PDF
            </button>
            <Link
              href={`/dashboard/vehicles/${vehicle.id}/edit`}
              className="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors"
            >
              Editează
            </Link>
            <button
              onClick={handleDelete}
              disabled={deleting}
              className="px-4 py-2 bg-red-50 text-red-600 border border-red-200 rounded-lg text-sm font-medium hover:bg-red-100 transition-colors disabled:opacity-50"
            >
              {deleting ? "Se șterge..." : "Șterge"}
            </button>
          </div>
        )}
      </div>

      {/* Detalii */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b bg-gray-50">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
            Informații vehicul
          </h2>
        </div>
        <dl className="divide-y divide-gray-100">
          {fields.map(({ label, value }) => (
            <div key={label} className="grid grid-cols-2 px-6 py-3">
              <dt className="text-sm text-gray-500">{label}</dt>
              <dd className="text-sm font-medium text-gray-900">{value}</dd>
            </div>
          ))}
        </dl>
      </div>

      {/* Secțiuni viitoare */}
      <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-4">
        {["Alimentări", "Revizii"].map((section) => (
          <div
            key={section}
            className="bg-white rounded-xl border border-gray-200 p-4 text-center text-sm text-gray-400 shadow-sm"
          >
            {section} — disponibil în etapele viitoare
          </div>
        ))}
      </div>

      <DocumentsSection entityType="vehicle" entityId={vehicle.id} />
      <FuelSection vehicleId={vehicle.id} fuelType={vehicle.fuel_type} />
      <MaintenanceSection vehicleId={vehicle.id} currentKm={vehicle.current_km} />
    </div>
  );
}
