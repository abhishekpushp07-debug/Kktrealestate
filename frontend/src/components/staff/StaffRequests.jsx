import { useState } from "react";
import { toast } from "sonner";
import { Check, X } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { fmtDateTime } from "@/lib/format";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { NativeSelect } from "@/components/common/EliteInputs";

function RequestRow({ r, roles, onDone }) {
  const [role, setRole] = useState("");
  const [rejecting, setRejecting] = useState(false);
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const act = async (path, body, msg) => {
    setBusy(true);
    try {
      await api.post(`/staff/requests/${r.id}/${path}`, body);
      toast.success(msg);
      onDone();
    } catch (e) {
      toast.error(errMsg(e));
      onDone();
    } finally {
      setBusy(false);
    }
  };
  return (
    <li className="card space-y-3 p-4" data-testid={`staff-request-${r.id}`}>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <p className="text-[15px] font-semibold text-ink-950">{r.name}</p>
        <p className="text-xs text-txt-muted">{fmtDateTime(r.created_at)}</p>
      </div>
      <p className="text-sm text-txt-secondary" data-testid={`staff-request-phone-${r.id}`}>
        {r.phone}
      </p>
      {rejecting ? (
        <div className="space-y-2">
          <input
            className="input !h-11"
            placeholder="Reason (shown to them at sign-in)"
            value={reason}
            onChange={(e) => setReason(e.target.value.slice(0, 200))}
            data-testid={`staff-request-reason-${r.id}`}
          />
          <div className="flex gap-2">
            <Button
              variant="soft"
              className="!h-12 !min-h-[48px] flex-1"
              why={reason.trim().length < 3 ? "A reason is needed" : undefined}
              disabled={busy || reason.trim().length < 3}
              onClick={() => act("reject", { reason }, "Request rejected")}
              data-testid={`staff-request-reject-confirm-${r.id}`}
            >
              Reject
            </Button>
            <Button
              variant="ghost"
              className="!h-12 !min-h-[48px]"
              onClick={() => setRejecting(false)}
              data-testid={`staff-request-reject-back-${r.id}`}
            >
              Back
            </Button>
          </div>
        </div>
      ) : (
        <div className="flex flex-wrap gap-2">
          <NativeSelect
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="!h-11 min-w-0 flex-1 basis-48"
            aria-label="Role"
            data-testid={`staff-request-role-${r.id}`}
          >
            <option value="">Choose a role…</option>
            {roles.map((x) => (
              <option key={x.id} value={x.id}>
                {x.name}
              </option>
            ))}
          </NativeSelect>
          <Button
            variant="primary"
            className="!h-12 !min-h-[48px]"
            why={!role ? "Choose a role first" : undefined}
            disabled={busy || !role}
            onClick={() => act("approve", { role_id: role }, `${r.name} can sign in now`)}
            data-testid={`staff-request-approve-${r.id}`}
          >
            <Check className="h-4 w-4" />
            Approve
          </Button>
          <Button
            variant="soft"
            className="!h-12 !min-h-[48px]"
            onClick={() => setRejecting(true)}
            data-testid={`staff-request-reject-${r.id}`}
          >
            <X className="h-4 w-4" />
            Reject
          </Button>
        </div>
      )}
    </li>
  );
}

export function StaffRequests({ open, onOpenChange, roles, onChanged }) {
  const { data, reload } = useFetch(open ? "/staff/requests?status=pending" : null);
  const items = data?.items || [];
  const done = () => {
    reload?.();
    onChanged?.();
  };
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent
        className="v2 w-full overflow-y-auto sm:max-w-lg"
        data-testid="staff-requests-sheet"
      >
        <SheetHeader>
          <SheetTitle className="font-display text-xl">Staff requests ({items.length})</SheetTitle>
        </SheetHeader>
        <p className="mt-1 text-sm text-txt-secondary">
          Approve with a role: they then see only what that role opens. Phones are not SMS-checked —
          your approval is the check.
        </p>
        {items.length === 0 ? (
          <p className="mt-8 text-sm text-txt-muted" data-testid="staff-requests-empty">
            No requests waiting.
          </p>
        ) : (
          <ul className="mt-6 space-y-3">
            {items.map((r) => (
              <RequestRow key={r.id} r={r} roles={roles} onDone={done} />
            ))}
          </ul>
        )}
      </SheetContent>
    </Sheet>
  );
}
