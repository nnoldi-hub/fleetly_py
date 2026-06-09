"use client";

import { useAuth } from "@/hooks/use-auth";

export default function DashboardPage() {
  const { user, company } = useAuth();

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">
          Bun venit, {user?.full_name ?? "..."}!
        </h1>
        <p className="text-gray-500 mt-1">{company?.name}</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Vehicule active", value: "—" },
          { label: "Documente expirate", value: "—" },
          { label: "Revizii în așteptare", value: "—" },
          { label: "Incidente deschise", value: "—" },
        ].map((card) => (
          <div key={card.label} className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
            <p className="text-sm text-gray-500">{card.label}</p>
            <p className="text-3xl font-bold text-gray-900 mt-1">{card.value}</p>
          </div>
        ))}
      </div>

      <p className="mt-8 text-sm text-gray-400">
        Datele reale vor apărea după completarea etapelor 2–8.
      </p>
    </div>
  );
}

