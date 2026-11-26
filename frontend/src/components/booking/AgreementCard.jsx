import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { inr, fmtDate } from "@/lib/format";
import { businessToday } from "@/lib/businessDay";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, StatusPill } from "@/components/v2";
import { Select } from "@/components/v2/Select";
import { DateInput } from "@/components/common/DateInput";
import { WhyDisabled } from "@/components/common/WhyDisabled";
import { ResumableUpload } from "@/components/common/ResumableUpload";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet";

const r = (p) => inr((p || 0) / 100);

function Fact({ label, value, testId, strong }) {
  return (
    <div className="min-w-[9rem]" data-testid={testId}>
      <div className="e-caps text-[11px] text-[#8f9ab0]">{label}</div>
      <div className={strong ? "text-lg font-semibold" : "text-sm"}>{value}</div>
    </div>
  );
}

/** 3A REQ-534: the Agreement card on the booking overview. */
export function AgreementCard({ b, onChanged, label, pre }) {
  const [c, setC] = useState(null);
  const [open, setOpen] = useState(false);
  const [ask, setAsk] = useState(null);
  const load = useCallback(
    () =>
      api
        .get(`/bookings/${b.id}/agreement`)
        .then((x) => setC(x.data))
        .catch(() => setC(null)),
    [b.id],
  );
  useEffect(() => {
    if (pre === undefined) load();
    else setC(pre); // 5S S2: the booking bundle hands it in (and hands in a fresh one on every reload)
  }, [load, b.summary, pre]);
  if (!c) return null;
  const done = () => {
    if (pre === undefined) load();
    onChanged();
  };
  const signed = c.status.startsWith("Signed") || c.status === "Registered";
  return (
    <div id="agreement">
      <Card testId="agreement-card">
        <div className="flex flex-wrap items-center gap-3">
          <h3 className="e-caps-blue">Agreement</h3>
          {label && (
            <span className="text-sm font-medium" data-testid="agreement-card-label">
              {label}
            </span>
          )}
          <StatusPill status={c.status} testId="agreement-status" />
          {c.days_in_status != null && (
            <span className="text-xs text-[#8f9ab0]" data-testid="agreement-days">
              {c.days_in_status} days · since {fmtDate(c.since)}
            </span>
          )}
          {c.rule === "proportional" && (
            <span className="e-tag-teal text-xs" data-testid="agreement-rule">
              Old rule: proportional
            </span>
          )}
          <div className="ml-auto flex gap-2">
            {c.can_ask_full_p5 && (
              <Button variant="outline" onClick={() => setAsk(true)} data-testid="ask-full-p5-btn">
                Ask for full P5
              </Button>
            )}
            {!signed && b.status === "Active" && (
              <Button onClick={() => setOpen(true)} data-testid="agreement-done-btn">
                Agreement done
              </Button>
            )}
            {signed && c.status !== "Registered" && (
              <Button
                variant="outline"
                onClick={() => setOpen("reg")}
                data-testid="agreement-register-btn"
              >
                Add registration
              </Button>
            )}
          </div>
        </div>
        <div className="mt-4 flex flex-wrap gap-6">
          <Fact label="P5 total" value={r(c.p5_net_paise)} testId="agreement-p5-total" />
          <Fact
            label="P5 received (cleared)"
            value={r(c.p5_received_paise)}
            testId="agreement-p5-received"
          />
          <Fact label="P5 left" value={r(c.p5_left_paise)} testId="agreement-p5-left" strong />
          <Fact
            label="Account received"
            value={r(c.account_received_paise)}
            testId="agreement-account-received"
          />
          <Fact
            label="Total agreement value"
            value={r(c.agreement_value_paise)}
            testId="agreement-value"
          />
        </div>
        {c.pending_cheques_paise > 0 && (
          <p className="mt-3 text-xs text-[#b7791f]" data-testid="agreement-pending-cheques">
            Cheques still to clear: {r(c.pending_cheques_paise)} — they count once cleared.
          </p>
        )}
        {c.account_billed_above_cap && (
          <p
            className="mt-3 rounded-md bg-brick-50 px-3 py-2 text-sm font-semibold text-brick"
            data-testid="agreement-beyond-cap-banner"
          >
            Account billing beyond 10 % — agreement pending. Complete the agreement immediately.
          </p>
        )}
        {c.account_above_cap && (
          <p className="mt-3 text-xs text-[#5b6b85]" data-testid="agreement-above-cap">
            Account above 10 % before agreement — allowed, noted. The extra over the{" "}
            {r(c.cap_paise)} billed stays as an advance.
          </p>
        )}
        {c.paper_missing && (
          <p className="mt-3 text-xs text-[#c53030]" data-testid="agreement-paper-missing">
            Agreement paper missing — upload the signed copy.
          </p>
        )}
        {ask && <AskFullP5 b={b} c={c} onClose={() => setAsk(null)} onDone={done} />}
        {open && (
          <AgreementForm
            b={b}
            c={c}
            registrationOnly={open === "reg"}
            onClose={() => setOpen(false)}
            onDone={done}
          />
        )}
      </Card>
    </div>
  );
}

function AskFullP5({ b, c, onClose, onDone }) {
  const [due, setDue] = useState(businessToday());
  const amount = c.p5_net_paise - c.p5_billed_paise;
  const go = () =>
    api
      .post(`/bookings/${b.id}/agreement/ask-p5`, { due_date: due })
      .then((x) => {
        toast.success(`${x.data.demand_number} raised for ${r(x.data.cash_paise)}`);
        onClose();
        onDone();
      })
      .catch((e) => toast.error(errMsg(e)));
  return (
    <Sheet open onOpenChange={(v) => !v && onClose()}>
      <SheetContent data-testid="ask-full-p5-sheet">
        <SheetHeader>
          <SheetTitle>Ask for full P5</SheetTitle>
          <SheetDescription>
            One P5 bill for the P5 not yet billed. No Account bill.
          </SheetDescription>
        </SheetHeader>
        <div className="mt-6 space-y-4">
          <Fact label="P5 bill" value={r(amount)} testId="ask-full-p5-amount" strong />
          <label className="block text-sm">
            Due date
            <DateInput
              value={due}
              min={businessToday()}
              onChange={(e) => setDue(e.target.value)}
              data-testid="ask-full-p5-due"
            />
          </label>
          <div className="flex gap-2">
            <Button onClick={go} data-testid="ask-full-p5-confirm">
              Raise P5 bill
            </Button>
            <Button variant="outline" onClick={onClose} data-testid="ask-full-p5-cancel">
              Cancel
            </Button>
          </div>
        </div>
      </SheetContent>
    </Sheet>
  );
}

function Part({ n, title, children }) {
  return (
    <section className="rounded-xl border border-[#e3e8f0] p-4" data-testid={`agreement-part-${n}`}>
      <div className="mb-3 flex items-center gap-2">
        <span className="grid h-6 w-6 place-items-center rounded-full bg-[#0f2a4a] text-xs text-white">
          {n}
        </span>
        <h4 className="text-sm font-semibold">{title}</h4>
      </div>
      {children}
    </section>
  );
}

async function filesOf(b, kind) {
  const x = await api.get("/files", { params: { entity_type: "booking", entity_id: b.id, kind } });
  return (x.data.items || x.data || []).map((f) => f.id);
}

/** 3A REQ-535: Agreement done — a drawer in five parts. */
function AgreementForm({ b, c, registrationOnly, onClose, onDone }) {
  const [f, setF] = useState({ signed_on: businessToday(), mode: "In person" });
  const [reg, setReg] = useState({});
  const [papers, setPapers] = useState([]);
  const [regPapers, setRegPapers] = useState([]);
  const [pre, setPre] = useState(null);
  const set = (k) => (e) => setF((s) => ({ ...s, [k]: e?.target ? e.target.value : e }));
  const setR = (k) => (e) => setReg((s) => ({ ...s, [k]: e?.target ? e.target.value : e }));
  const blocked = c.rule === "p5_first" && c.p5_left_paise > 0;
  const needOverride = blocked && !f.override_reason?.trim();
  const regBody = () => {
    const num = (v) => (v === undefined || v === "" ? null : Number(v));
    return {
      ...reg,
      stamp_duty: num(reg.stamp_duty),
      registration_fee: num(reg.registration_fee),
      registration_file_ids: regPapers,
    };
  };
  const body = () => ({
    ...f,
    paper_file_ids: papers,
    registration: reg.registered_on ? regBody() : null,
  });
  useEffect(() => {
    if (registrationOnly || !papers.length || (blocked && !c.can_override)) return;
    api
      .post(`/bookings/${b.id}/agreement`, { ...body(), preview: true })
      .then((x) => setPre(x.data))
      .catch(() => setPre(null));
    // eslint-disable-next-line react-hooks/exhaustive-deps -- preview refreshes on the inputs that change the catch-up
  }, [papers, f.signed_on, f.override_reason]);
  const why = registrationOnly
    ? !reg.registered_on && "Pick the registration date"
    : !papers.length
      ? "Upload the signed agreement first"
      : blocked && !c.can_override
        ? `P5 ${r(c.p5_left_paise)} is still to be received — the agreement can be done only after the full P5 is cleared`
        : needOverride && "Write why the agreement is done before full P5";
  const save = () =>
    (registrationOnly
      ? api.post(`/bookings/${b.id}/agreement/registration`, regBody())
      : api.post(`/bookings/${b.id}/agreement`, body())
    )
      .then((x) => {
        toast.success(
          registrationOnly
            ? "Registration saved"
            : `Agreement done${x.data.bills?.length ? ` · ${x.data.bills.join(", ")} raised` : ""}`,
        );
        onClose();
        onDone();
      })
      .catch((e) => toast.error(errMsg(e)));
  const upload = (kind, put) => (
    <ResumableUpload
      testId={`agreement-upload-${kind}`}
      meta={{ kind, entity_type: "booking", entity_id: b.id }}
      accept=".pdf,image/*"
      label="Upload"
      onDone={() => filesOf(b, kind).then(put)}
    />
  );
  return (
    <Sheet open onOpenChange={(v) => !v && onClose()}>
      <SheetContent className="w-full overflow-y-auto sm:max-w-xl" data-testid="agreement-form">
        <SheetHeader>
          <SheetTitle>{registrationOnly ? "Add registration" : "Agreement done"}</SheetTitle>
          <SheetDescription>
            {b.booking_number} · {b.customer_name}
          </SheetDescription>
        </SheetHeader>
        <div className="mt-6 space-y-4">
          {!registrationOnly && (
            <>
              <Part n={1} title="Readiness">
                <div className="flex flex-wrap gap-6">
                  <Fact label="P5 left" value={r(c.p5_left_paise)} testId="form-p5-left" strong />
                  <Fact
                    label="PAN on file"
                    value={c.kyc_pan_on_file ? "Yes" : "No"}
                    testId="form-pan"
                  />
                </div>
                {blocked && (
                  <div className="mt-3 space-y-2" data-testid="agreement-blocked">
                    <p className="text-sm text-[#c53030]">
                      P5 {r(c.p5_left_paise)} is still to be received — the agreement can be done
                      only after the full P5 is cleared.
                    </p>
                    {!c.can_override && (
                      <p className="text-xs text-[#5b6b85]" data-testid="agreement-override-hint">
                        The Owner or Super Admin can override with a reason.
                      </p>
                    )}
                    {c.can_override && (
                      <Input
                        placeholder="Owner override — why now"
                        value={f.override_reason || ""}
                        onChange={set("override_reason")}
                        data-testid="agreement-override-reason"
                      />
                    )}
                  </div>
                )}
              </Part>
              <Part n={2} title="Signing">
                <Fact
                  label="Total agreement value (Account + GST)"
                  value={r(c.agreement_value_paise)}
                  testId="form-agreement-value"
                />
                <div className="mt-3 grid gap-3 sm:grid-cols-2">
                  <DateInput
                    value={f.signed_on}
                    min={String(b.booking_date || "").slice(0, 10)}
                    max={businessToday()}
                    onChange={set("signed_on")}
                    data-testid="agreement-signed-on-input"
                  />
                  <Select
                    options={["In person", "WhatsApp", "Email", "Courier"].map((m) => ({
                      value: m,
                      label: m,
                    }))}
                    value={f.mode}
                    onChange={(v) => setF((s) => ({ ...s, mode: v || "In person" }))}
                    allowAdd={false}
                    clearable={false}
                    testId="agreement-mode"
                  />
                  <Input
                    placeholder="Executed at"
                    onChange={set("executed_at")}
                    data-testid="agreement-place"
                  />
                  <Input
                    placeholder="Witness 1"
                    onChange={set("witness1")}
                    data-testid="agreement-witness1"
                  />
                  <Input
                    placeholder="Witness 2"
                    onChange={set("witness2")}
                    data-testid="agreement-witness2"
                  />
                  <Input
                    placeholder="Notes"
                    onChange={set("notes")}
                    data-testid="agreement-notes"
                  />
                </div>
              </Part>
              <Part n={3} title="Signed agreement copy (required)">
                {upload("agreement", setPapers)}
                <p className="mt-2 text-xs text-[#5b6b85]" data-testid="agreement-paper-count">
                  {papers.length ? `${papers.length} file(s) attached` : "No file yet"}
                </p>
              </Part>
            </>
          )}
          <Part n={registrationOnly ? 1 : 4} title="Registration (optional)">
            <div className="grid gap-3 sm:grid-cols-2">
              <DateInput
                value={reg.registered_on || ""}
                max={businessToday()}
                onChange={setR("registered_on")}
                data-testid="agreement-registered-on"
              />
              <Input
                placeholder="Registration no."
                onChange={setR("registration_no")}
                data-testid="agreement-reg-no"
              />
              <Input
                placeholder="Sub-registrar office"
                onChange={setR("sub_registrar")}
                data-testid="agreement-sro"
              />
              <Input
                type="number"
                min="0"
                placeholder="Stamp duty ₹ (fact, not a bill)"
                onChange={setR("stamp_duty")}
                data-testid="agreement-stamp-duty"
              />
              <Input
                type="number"
                min="0"
                placeholder="Registration fee ₹ (fact, not a bill)"
                onChange={setR("registration_fee")}
                data-testid="agreement-reg-fee"
              />
              <Select
                options={["Customer", "Builder", "Shared"].map((m) => ({
                  value: m,
                  label: `Paid by ${m}`,
                }))}
                value={reg.paid_by}
                onChange={setR("paid_by")}
                allowAdd={false}
                testId="agreement-reg-paid-by"
              />
            </div>
            <div className="mt-3">{upload("agreement_registration", setRegPapers)}</div>
          </Part>
          {!registrationOnly && (
            <Part n={5} title="What happens on save">
              {pre ? (
                <ul className="space-y-1 text-sm" data-testid="agreement-catch-up">
                  {pre.p5_bill_paise > 0 && (
                    <li>P5 bill {r(pre.p5_bill_paise)} — settled from the P5 already paid</li>
                  )}
                  {pre.catch_up_account_paise + pre.catch_up_cash_paise > 0 ? (
                    <li>
                      Catch-up bill {r(pre.catch_up_account_paise + pre.catch_up_cash_paise)}{" "}
                      (Account {r(pre.catch_up_account_paise)}) due {fmtDate(pre.due_date)}, with
                      its GST
                    </li>
                  ) : (
                    <li>Nothing outstanding — no catch-up bill</li>
                  )}
                </ul>
              ) : (
                <p className="text-sm text-[#8f9ab0]">
                  Upload the signed copy to see the bills this raises.
                </p>
              )}
            </Part>
          )}
          <WhyDisabled reason={why || null}>
            <Button disabled={!!why} onClick={save} className="w-full" data-testid="agreement-save">
              {registrationOnly ? "Save registration" : "Save — agreement done"}
            </Button>
          </WhyDisabled>
        </div>
      </SheetContent>
    </Sheet>
  );
}
