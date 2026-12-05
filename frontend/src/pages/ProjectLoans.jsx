import { useState } from "react";
import { toast } from "sonner";
import { CheckCircle2, Landmark, Plus } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { useAuth } from "@/context/AuthContext";
import { Card } from "@/components/v2";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { fmtDate } from "@/lib/format";
import { cn } from "@/lib/utils";
import { businessToday } from "@/lib/businessDay";
import { DateInput } from "@/components/common/DateInput";
import { NativeSelect } from "@/components/common/EliteInputs";

export const rs = (p) =>
  ((p || 0) / 100).toLocaleString("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  });
const today = () => businessToday();
const NEW = {
  bank: "",
  account_no: "",
  sanction_amount: "",
  sanction_date: today(),
  interest_pa: "",
  tenure_months: 60,
  moratorium_months: 0,
  repayment_type: "EMI",
  first_due_date: "",
};
const KINDS = [
  ["EMI", "EMI"],
  ["PRINCIPAL_INTEREST", "Principal + interest"],
  ["INTEREST_BULLET", "Interest only + bullet"],
  ["CUSTOM", "By hand"],
];

function NewLoan({ onDone }) {
  const [f, setF] = useState(NEW);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const save = async (e) => {
    e.preventDefault();
    try {
      const n = (k) => (f[k] === "" ? undefined : Number(f[k]));
      await api.post("/project-loans", {
        ...f,
        sanction_amount: n("sanction_amount"),
        interest_pa: n("interest_pa"),
        tenure_months: n("tenure_months"),
        moratorium_months: n("moratorium_months"),
        first_due_date: f.first_due_date || undefined,
      });
      toast.success("Loan added");
      setF(NEW);
      onDone();
    } catch (err) {
      toast.error(errMsg(err));
    }
  };
  const box = (k, label, type = "text") => (
    <label className="text-xs text-txt-muted">
      {label}
      <Input type={type} value={f[k]} onChange={set(k)} data-testid={`loan-${k}`} />
    </label>
  );
  return (
    <form
      onSubmit={save}
      className="grid grid-cols-2 gap-2 md:grid-cols-5"
      data-testid="loan-new-form"
    >
      {box("bank", "Bank")}
      {box("account_no", "Loan account no.")}
      {box("sanction_amount", "Sanction amount (₹)", "number")}
      {box("sanction_date", "Sanction date", "date")}
      {box("interest_pa", "Interest % a year", "number")}
      {box("tenure_months", "Tenure (months)", "number")}
      {box("moratorium_months", "Moratorium (months)", "number")}
      {box("first_due_date", "First due date", "date")}
      <label className="text-xs text-txt-muted">
        Repayment
        <select
          className="h-9 w-full rounded-md border border-line bg-surface px-2 text-sm"
          value={f.repayment_type}
          onChange={set("repayment_type")}
          data-testid="loan-repayment_type"
        >
          {KINDS.map(([v, l]) => (
            <option key={v} value={v}>
              {l}
            </option>
          ))}
        </select>
      </label>
      <Button type="submit" className="self-end" data-testid="loan-save-btn">
        Save loan
      </Button>
    </form>
  );
}

function Loan({ l, edit, reload }) {
  const [d, setD] = useState({ date: today(), amount: "", block_id: "" });
  const { data: towers } = useFetch(
    edit ? `/blocks?page_size=200${l.project_id ? `&project_id=${l.project_id}` : ""}` : null,
  );
  const disburse = async () => {
    try {
      const r = await api.post(`/project-loans/${l.id}/disbursements`, {
        date: d.date,
        amount: Number(d.amount),
        block_id: d.block_id || null,
      });
      if (r.data.warning) toast.warning(r.data.warning);
      else toast.success("Disbursement added");
      setD({ ...d, amount: "" });
      reload();
    } catch (err) {
      toast.error(errMsg(err));
    }
  };
  const [mk, setMk] = useState(null);
  const done = async () => {
    try {
      await api.post(`/project-loans/${l.id}/repayments/${mk.row.id}/done`, {
        paid_on: mk.paid_on,
        amount: Number(mk.amount),
        reference: mk.reference || null,
      });
      toast.success("Marked done");
      setMk(null);
      reload();
    } catch (err) {
      toast.error(errMsg(err));
    }
  };
  return (
    <Card testId={`loan-${l.id}`}>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="font-display text-lg font-semibold">
          {l.bank} · {l.account_no}
        </h2>
        <p className="text-sm" data-testid={`loan-summary-${l.id}`}>
          Sanctioned {rs(l.sanction_paise)} · Disbursed {rs(l.disbursed_paise)} · Still to draw{" "}
          {rs(l.still_to_draw_paise)} · {l.interest_pa}% · {l.done_count}/{l.schedule.length}{" "}
          repayments done
        </p>
      </div>
      {edit && (
        <div className="mt-2 flex flex-wrap items-end gap-2" data-testid={`loan-disburse-${l.id}`}>
          <DateInput
            value={d.date}
            onChange={(e) => setD({ ...d, date: e.target.value })}
            className="w-40"
          />
          <Input
            type="number"
            placeholder="Amount (₹)"
            value={d.amount}
            onChange={(e) => setD({ ...d, amount: e.target.value })}
            className="w-40"
            data-testid={`loan-disb-amount-${l.id}`}
          />
          <NativeSelect
            className="input w-56"
            value={d.block_id}
            onChange={(e) => setD({ ...d, block_id: e.target.value })}
            data-testid={`loan-disb-tower-${l.id}`}
          >
            <option value="">General (no tower)</option>
            {(towers?.items || []).map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </NativeSelect>
          <Button
            size="sm"
            onClick={disburse}
            why={"Enter an amount"}
            disabled={!d.amount}
            data-testid={`loan-disb-add-${l.id}`}
          >
            <Plus className="mr-1 h-4 w-4" /> Add disbursement
          </Button>
        </div>
      )}
      {l.disbursements.length > 0 && (
        <p className="mt-2 text-xs text-txt-muted">
          {l.disbursements
            .map((x) => `${fmtDate(x.date)} ${rs(x.amount_paise)} (${x.block_name})`)
            .join(" · ")}
        </p>
      )}
      <div className="mt-3 max-h-72 overflow-auto">
        <table className="w-full text-sm" data-testid={`loan-schedule-${l.id}`}>
          <thead className="sticky top-0 bg-surface-2 text-left text-xs uppercase text-txt-muted">
            <tr>
              <th className="px-2 py-1">#</th>
              <th className="px-2 py-1">Due</th>
              <th className="px-2 py-1">Kind</th>
              <th className="px-2 py-1 text-right">Amount</th>
              <th className="px-2 py-1">Status</th>
            </tr>
          </thead>
          <tbody>
            {l.schedule.map((r) => (
              <tr key={r.id} className="border-t border-line">
                <td className="px-2 py-1">{r.n}</td>
                <td className="px-2 py-1">{fmtDate(r.due_date)}</td>
                <td className="px-2 py-1">{r.kind}</td>
                <td className="px-2 py-1 text-right tabular-nums">{rs(r.amount_paise)}</td>
                <td
                  className={cn("px-2 py-1", r.status === "Late" && "font-semibold text-red-700")}
                >
                  <div className="flex items-center gap-2">
                    <StatusChip r={r} />
                    {r.status !== "Done" && edit && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() =>
                          setMk({
                            row: r,
                            paid_on: today(),
                            amount: String(r.amount_paise / 100),
                            reference: "",
                          })
                        }
                        data-testid={`loan-done-${r.id}`}
                      >
                        <CheckCircle2 className="mr-1 h-3.5 w-3.5" /> Mark done
                      </Button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <MarkDone mk={mk} setMk={setMk} onSave={done} />
    </Card>
  );
}

function StatusChip({ r }) {
  const tone = {
    Done: "bg-emerald-50 text-emerald-800 border-emerald-200",
    Late: "bg-red-50 text-red-700 border-red-300 font-semibold",
  }[r.status];
  return (
    <span
      className={cn(
        "rounded-full border px-2 py-0.5 text-xs",
        tone || "border-amber-200 bg-amber-50 text-amber-900",
      )}
      data-testid={`loan-status-${r.id}`}
    >
      {r.status}
      {r.status === "Done" && r.paid_on ? ` ${fmtDate(r.paid_on)}` : ""}
    </span>
  );
}

function MarkDone({ mk, setMk, onSave }) {
  return (
    <Dialog open={!!mk} onOpenChange={(o) => !o && setMk(null)}>
      <DialogContent data-testid="loan-done-dialog">
        <DialogHeader>
          <DialogTitle>
            Mark repayment done{mk ? ` — due ${fmtDate(mk.row.due_date)}` : ""}
          </DialogTitle>
        </DialogHeader>
        {mk && (
          <div className="grid gap-3">
            <label className="text-sm">
              Paid on
              <DateInput
                value={mk.paid_on}
                onChange={(e) => setMk({ ...mk, paid_on: e.target.value })}
                data-testid="loan-done-date"
              />
            </label>
            <label className="text-sm">
              Amount (₹)
              <Input
                type="number"
                value={mk.amount}
                onChange={(e) => setMk({ ...mk, amount: e.target.value })}
                data-testid="loan-done-amount"
              />
            </label>
            <label className="text-sm">
              Reference
              <Input
                value={mk.reference}
                placeholder="UTR / cheque no."
                onChange={(e) => setMk({ ...mk, reference: e.target.value })}
                data-testid="loan-done-reference"
              />
            </label>
            <Button
              why={"Enter the amount paid"}
              disabled={!Number(mk.amount)}
              onClick={onSave}
              data-testid="loan-done-save"
            >
              Save
            </Button>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}

/** R0-B REQ-476…480: bank project loans — a reminder ledger, never customer money. */
export default function ProjectLoansPage() {
  const { can } = useAuth();
  const { data, reload } = useFetch("/project-loans");
  const { data: all } = useFetch("/project-loans/money/all-sources");
  const [adding, setAdding] = useState(false);
  return (
    <div className="space-y-4" data-testid="project-loans-page">
      <header className="flex items-end justify-between">
        <div>
          <h1 className="flex items-center gap-2 font-display text-2xl font-semibold">
            <Landmark className="h-6 w-6 text-gold" /> Project loans
          </h1>
          <p className="text-sm text-txt-muted">
            Bank loans for construction. Repayments never touch customer money.
          </p>
        </div>
        {can("finance.project_loan.create") && (
          <Button onClick={() => setAdding((a) => !a)} data-testid="loan-new-btn">
            <Plus className="mr-1 h-4 w-4" /> New loan
          </Button>
        )}
      </header>
      {all && (
        <Card testId="money-all-sources">
          <p className="text-xs uppercase text-txt-muted">Money from all sources</p>
          <p className="text-2xl font-semibold tabular-nums" data-testid="money-all-sources-total">
            {rs(all.total_paise)}
          </p>
          <p className="text-xs text-txt-muted">
            P5 mode {rs(all.p5_paise)} · Account {rs(all.account_paise)} · Home loan{" "}
            {rs(all.home_loan_paise)} · Family {rs(all.family_paise)} · Project loans{" "}
            {rs(all.project_loan_paise)}
          </p>
        </Card>
      )}
      {adding && (
        <Card>
          <NewLoan
            onDone={() => {
              setAdding(false);
              reload();
            }}
          />
        </Card>
      )}
      {(data?.items || []).length === 0 && (
        <p className="text-sm text-txt-muted" data-testid="loans-empty">
          No project loans yet
        </p>
      )}
      {(data?.items || []).map((l) => (
        <Loan key={l.id} l={l} edit={can("finance.project_loan.edit")} reload={reload} />
      ))}
    </div>
  );
}
