import { AlertTriangle, FileText } from "lucide-react";
import { useFetch } from "@/hooks/useList";
import { BASE_PATH } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

/** R0: which receipts have an Elite tax invoice / P5 receipt (one batched lookup per list). */
export function useEliteDocs(ids) {
  const { can } = useAuth();
  const key = (ids || []).filter(Boolean).join(",");
  const { data } = useFetch(
    key && can("finance.payment.view") ? `/doc-series/lookup?ids=${key}` : null,
  );
  return data?.items || {};
}

export const eliteDocUrl = (id) => `${BASE_PATH}/api/payments/${id}/document`;

/** Download link for the Elite document; renders nothing for receipts posted before R0. */
export function EliteDocLink({ id, docs, className = "btn btn-ghost btn-sm" }) {
  const { can } = useAuth();
  const d = docs?.[id];
  if (!d || !can("finance.receipt.download")) return null;
  return (
    <a
      href={eliteDocUrl(id)}
      target="_blank"
      rel="noreferrer"
      className={className}
      title={`${d.kind} ${d.number}`}
      data-testid={`elite-doc-link-${id}`}
    >
      <FileText className="h-3.5 w-3.5 text-gold" />
    </a>
  );
}

/** R0: "Complete company details for tax invoices" while GSTIN / PAN / RERA / bank details are missing. */
export function CompanyDetailsWarning({ testId = "company-details-warning" }) {
  const { data } = useFetch("/doc-series/company-check");
  const missing = data?.missing || [];
  if (!missing.length) return null;
  return (
    <div
      className="flex items-start gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900"
      data-testid={testId}
    >
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
      <span>
        Complete company details for tax invoices — missing: {missing.join(", ")}. Invoices print
        them as “not set” until filled.
      </span>
    </div>
  );
}
