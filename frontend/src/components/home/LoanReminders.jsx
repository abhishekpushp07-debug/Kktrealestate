import { Link } from "react-router-dom";
import { Landmark } from "lucide-react";
import { cn } from "@/lib/utils";
import { fmtDate } from "@/lib/format";
import { rs } from "@/pages/ProjectLoans";
import { useFetch } from "@/hooks/useList";
import { useAuth } from "@/context/AuthContext";

/** R0 REQ-479: project-loan repayments due within 5 days (red when late) until marked done (5S: from the Home bundle). */
export function LoanReminders({ data: pre }) {
  const { can } = useAuth();
  const own = pre === undefined && can("finance.project_loan.view"); // no bundle extras (switch off) → own call
  const { data: fetched } = useFetch(own ? "/project-loans/reminders/home" : null);
  const data = pre === undefined ? fetched : pre;
  const items = data?.items || [];
  if (!items.length) return null;
  return (
    <div className="space-y-1" data-testid="home-loan-reminders">
      {items.map((r) => (
        <Link
          key={r.row_id}
          to="/project-loans"
          className={cn(
            "flex items-center gap-2 rounded-md border px-3 py-2 text-sm",
            r.late
              ? "border-red-300 bg-red-50 text-red-800"
              : "border-amber-300 bg-amber-50 text-amber-900",
          )}
          data-testid={`home-loan-reminder-${r.row_id}`}
        >
          <Landmark className="h-4 w-4" />
          Project loan ({r.bank}): {rs(r.amount_paise)} due on {fmtDate(r.due_date)}
          {r.late ? " — late, not marked done" : " — not marked done"}
        </Link>
      ))}
    </div>
  );
}
