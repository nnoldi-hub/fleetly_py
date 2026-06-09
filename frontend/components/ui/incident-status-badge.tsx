"use client";

import {
  INCIDENT_STATUS_COLORS,
  INCIDENT_STATUS_LABELS,
  type IncidentStatus,
} from "@/lib/types/incident";

export function IncidentStatusBadge({ status }: { status: IncidentStatus }) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${INCIDENT_STATUS_COLORS[status]}`}
    >
      {INCIDENT_STATUS_LABELS[status]}
    </span>
  );
}
