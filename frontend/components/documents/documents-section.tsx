"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { documentsApi } from "@/lib/api/documents";
import { useAuth } from "@/hooks/use-auth";
import { ApiError } from "@/lib/api-client";
import {
  DOC_TYPE_LABELS,
  EXPIRY_STATUS_COLORS,
  EXPIRY_STATUS_LABELS,
  type Document,
  type DocumentEntityType,
  type DocumentType,
} from "@/lib/types/document";

interface Props {
  entityType: DocumentEntityType;
  entityId: string;
}

const DOC_TYPES_VEHICLE: DocumentType[] = ["itp", "rca", "casco", "vignette", "registration", "other"];
const DOC_TYPES_DRIVER: DocumentType[] = ["driver_license", "medical", "other"];

export function DocumentsSection({ entityType, entityId }: Props) {
  const { accessToken } = useAuth();
  const [docs, setDocs] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  const [form, setForm] = useState({
    doc_type: entityType === "vehicle" ? "itp" : "driver_license",
    expiry_date: "",
    notes: "",
  });

  const load = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    try {
      const params = entityType === "vehicle"
        ? { vehicle_id: entityId }
        : { driver_id: entityId };
      const data = await documentsApi.list(params, accessToken);
      setDocs(data.items);
    } finally {
      setLoading(false);
    }
  }, [accessToken, entityType, entityId]);

  useEffect(() => { load(); }, [load]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append("doc_type", form.doc_type);
      fd.append("entity_type", entityType);
      if (entityType === "vehicle") fd.append("vehicle_id", entityId);
      else fd.append("driver_id", entityId);
      if (form.expiry_date) fd.append("expiry_date", form.expiry_date);
      if (form.notes) fd.append("notes", form.notes);
      const file = fileRef.current?.files?.[0];
      if (file) fd.append("file", file);

      await documentsApi.upload(fd, accessToken ?? undefined);
      setShowForm(false);
      setForm({ doc_type: entityType === "vehicle" ? "itp" : "driver_license", expiry_date: "", notes: "" });
      if (fileRef.current) fileRef.current.value = "";
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Eroare la upload");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Ștergi documentul?")) return;
    await documentsApi.delete(id, accessToken ?? undefined);
    await load();
  };

  const docTypes = entityType === "vehicle" ? DOC_TYPES_VEHICLE : DOC_TYPES_DRIVER;

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden mt-6">
      <div className="flex items-center justify-between px-6 py-4 border-b bg-gray-50">
        <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Documente</h2>
        <button
          onClick={() => setShowForm((v) => !v)}
          className="text-sm text-blue-600 hover:underline font-medium"
        >
          {showForm ? "Anulează" : "+ Adaugă document"}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleUpload} className="px-6 py-4 border-b bg-blue-50 space-y-3">
          {error && <p className="text-red-600 text-sm">{error}</p>}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Tip document *</label>
              <select
                value={form.doc_type}
                onChange={(e) => setForm((f) => ({ ...f, doc_type: e.target.value }))}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
              >
                {docTypes.map((t) => (
                  <option key={t} value={t}>{DOC_TYPE_LABELS[t]}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Dată expirare</label>
              <input
                type="date"
                value={form.expiry_date}
                onChange={(e) => setForm((f) => ({ ...f, expiry_date: e.target.value }))}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Fișier{" "}
              <span className="text-gray-400 font-normal">(PDF, JPG, PNG — max 10 MB)</span>
            </label>
            <input
              ref={fileRef}
              type="file"
              accept=".pdf,.jpg,.jpeg,.png,.webp"
              className="w-full text-sm text-gray-600 file:mr-3 file:py-1 file:px-3 file:rounded file:border-0 file:text-sm file:font-medium file:bg-blue-100 file:text-blue-700 hover:file:bg-blue-200"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Note</label>
            <input
              type="text"
              value={form.notes}
              onChange={(e) => setForm((f) => ({ ...f, notes: e.target.value }))}
              placeholder="Opțional"
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
          </div>
          <button
            type="submit"
            disabled={uploading}
            className="px-4 py-2 bg-blue-600 text-white rounded text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
          >
            {uploading ? "Se încarcă..." : "Salvează documentul"}
          </button>
        </form>
      )}

      {loading ? (
        <div className="px-6 py-8 text-center text-gray-400 text-sm">Se încarcă...</div>
      ) : docs.length === 0 ? (
        <div className="px-6 py-8 text-center text-gray-400 text-sm">Niciun document adăugat.</div>
      ) : (
        <ul className="divide-y divide-gray-100">
          {docs.map((doc) => (
            <li key={doc.id} className="flex items-center justify-between px-6 py-3">
              <div className="flex items-center gap-3 min-w-0">
                <span className="font-medium text-sm text-gray-900">
                  {DOC_TYPE_LABELS[doc.doc_type]}
                </span>
                <span
                  className={`inline-flex text-xs px-2 py-0.5 rounded-full font-medium ${EXPIRY_STATUS_COLORS[doc.expiry_status]}`}
                >
                  {doc.expiry_date
                    ? new Date(doc.expiry_date).toLocaleDateString("ro-RO")
                    : EXPIRY_STATUS_LABELS[doc.expiry_status]}
                </span>
                {doc.file_name && (
                  <span className="text-xs text-gray-400 truncate">{doc.file_name}</span>
                )}
              </div>
              <div className="flex items-center gap-3 shrink-0">
                {doc.file_name && (
                  <a
                    href={documentsApi.downloadUrl(doc.id)}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-xs text-blue-600 hover:underline"
                  >
                    Descarcă
                  </a>
                )}
                <button
                  onClick={() => handleDelete(doc.id)}
                  className="text-xs text-red-500 hover:text-red-700"
                >
                  Șterge
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
