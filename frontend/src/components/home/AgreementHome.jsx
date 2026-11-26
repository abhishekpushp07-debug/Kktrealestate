import { Link } from "react-router-dom";
import { FileSignature } from "lucide-react";
import { useFetch } from "@/hooks/useList";
import { useAuth } from "@/context/AuthContext";

/** 3A REQ-540: agreement counts on Home, linking to the Agreement desk (5S S2: counts only, not the 1,500 desk rows). */
export function AgreementHome() {
  const { can } = useAuth();
  const ok = can("sales.agreement.view") || can("sales.agreement.mark");
  const { data } = useFetch(ok ? "/bookings/agreement-desk/list?counts_only=true" : null);
  if (!data) return null;
  const c = data.counts || {};
  const ready = c["Ready for agreement"] || 0;
  return (
    <Link
      to="/agreement-desk"
      className="flex flex-wrap items-center gap-x-4 gap-y-1 rounded-md border px-3 py-2 text-sm hover:bg-warm-100"
      data-testid="home-agreement-card"
    >
      <FileSignature className="h-4 w-4" />
      <span data-testid="home-agreement-ready">{ready} ready for agreement</span>
      <span data-testid="home-agreement-not-ready">{c["Not ready"] || 0} not ready</span>
      {data.account_beyond_cap_count > 0 && (
        <span className="font-semibold text-brick" data-testid="home-agreement-beyond-cap">
          Account billing beyond 10 % — agreement pending: {data.account_beyond_cap_count}
        </span>
      )}
    </Link>
  );
}
