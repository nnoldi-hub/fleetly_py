"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { driversApi } from "@/lib/api/drivers";
import { useAuth } from "@/hooks/use-auth";
import { LicenseBadge } from "@/components/ui/license-badge";
import { ApiError } from "@/lib/api-client";
import type { Driver } from "@/lib/types/driver";
import { DocumentsSection } from "@/components/documents/documents-section";

export default function DriverDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { accessToken, user } = useAuth();
  const [driver, setDriver] = useState<Driver | null>(null);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");

  const driverId = params.id as string;
  const canEdit = user?.role === "admin" || user?.role === "manager";

  useEffect(() => {
    if (!accessToken) return;
    driversApi
      .get(driverId, accessToken)
      .then(setDriver)
      .catch(() => setError("Șoferul nu a fost găsit"))
      .finally(() => setLoading(false));
  }, [driverId, accessToken]);

  const handleDelete = async () => {
    if (!confirm("Ești sigur că vrei să ștergi acest șofer?")) return;
    setDeleting(true);
    try {
      await driversApi.delete(driverId, accessToken ?? undefined);
      router.push("/dashboard/drivers");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la ștergere");
      setDeleting(false);
    }
  };

  if (loading) return <div className="p-8 text-center text-gray-400 text-sm">Se încarcă...</div>;

  if (error || !driver) {
    return (
      <div className="p-8 text-center">
        <p className="text-gray-500">{error || "Șofer negăsit"}</p>
        <Link href="/dashboard/drivers" className="text-blue-600 text-sm mt-3 inline-block hover:underline">
          ← Înapoi la șoferi
        </Link>
      </div>
    );
  }

  const fields = [
    { label: "Nume complet", value: driver.full_name },
    { label: "Email", value: driver.email ?? "—" },
    { label: "Telefon", value: driver.phone ?? "—" },
    { label: "Nr. permis", value: driver.license_number ?? "—" },
    { label: "Categorie permis", value: driver.license_category ? `Cat. ${driver.license_category}` : "—" },
    {
      label: "Expirare permis",
      value: driver.license_expiry
        ? new Date(driver.license_expiry).toLocaleDateString("ro-RO")
        : "—",
    },
  ];

  return (
    <div className="p-8 max-w-2xl">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-500 mb-6">
        <Link href="/dashboard/drivers" className="hover:text-gray-700">Șoferi</Link>
        <span>/</span>
        <span className="text-gray-900 font-medium">{driver.full_name}</span>
      </div>

      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{driver.full_name}</h1>
          <div className="mt-2">
            <LicenseBadge status={driver.license_status} />
          </div>
        </div>
        {canEdit && (
          <button
            onClick={handleDelete}
            disabled={deleting}
            className="px-4 py-2 bg-red-50 text-red-600 border border-red-200 rounded-lg text-sm font-medium hover:bg-red-100 transition-colors disabled:opacity-50"
          >
            {deleting ? "Se șterge..." : "Șterge"}
          </button>
        )}
      </div>

      {/* Detalii */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b bg-gray-50">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
            Informații șofer
          </h2>
        </div>
        <dl className="divide-y divide-gray-100">
          {fields.map(({ label, value }) => (
            <div key={label} className="grid grid-cols-2 px-6 py-3">
              <dt className="text-sm text-gray-500">{label}</dt>
              <dd className="text-sm font-medium text-gray-900">{value}</dd>
            </div>
          ))}
          <div className="grid grid-cols-2 px-6 py-3">
            <dt className="text-sm text-gray-500">Vehicul alocat</dt>
            <dd className="text-sm font-medium text-gray-900">
              {driver.assigned_vehicle_id ? (
                <Link
                  href={`/dashboard/vehicles/${driver.assigned_vehicle_id}`}
                  className="text-blue-600 hover:underline"
                >
                  Vezi vehiculul →
                </Link>
              ) : (
                "Niciun vehicul"
              )}
            </dd>
          </div>
        </dl>
      </div>

      <DocumentsSection entityType="driver" entityId={driver.id} />
    </div>
  );
}
