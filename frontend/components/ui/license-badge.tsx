"use client";

import { LICENSE_STATUS_COLORS, LICENSE_STATUS_LABELS, type LicenseStatus } from "@/lib/types/driver";

export function LicenseBadge({ status }: { status: LicenseStatus }) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${LICENSE_STATUS_COLORS[status]}`}
    >
      {LICENSE_STATUS_LABELS[status]}
    </span>
  );
}
