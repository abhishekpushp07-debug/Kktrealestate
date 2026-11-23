import { useCallback, useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Plus, Trash2 } from "lucide-react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/common/EliteInputs";
import { useStages } from "./StagePlanTemplates";
import { useProjectTowers } from "./useProjectTowers";

const num = (v) => parseFloat(v) || 0;
const r2 = (v) => Math.round(v * 100) / 100;

export function copyTemplate(tpl, towerStages, meta) {
  const pct = {};
  const time = [];
  const notCopied = [];
  const ids = towerStages.map((s) => s.stage_id);
  const booking = ids.find(
    (id) => meta[id]?.code === "BOOKING" || meta[id]?.auto_complete_on_booking,
  );
  const possession = ids.find((id) => meta[id]?.is_possession);
  for (const i of tpl.installments) {
    const target =
      i.trigger === "stage"
        ? ids.includes(i.stage_id)
          ? i.stage_id
          : null
        : i.trigger === "on_booking"
          ? booking
          : i.trigger === "on_possession"
            ? possession
            : null;
    if (target) pct[target] = r2(num(pct[target]) + i.percent);
    else if (i.trigger === "on_booking")
      time.push({
        k: `${i.label}-${time.length}`,
        name: i.label || "On booking",
        days: 0,
        percent: i.percent,
      });
    else if (i.trigger === "days_after_booking")
      time.push({
        k: `${i.label}-${time.length}`,
        name: i.label,
        days: i.days ?? 0,
        percent: i.percent,
      });
    else notCopied.push(i.label || meta[i.stage_id]?.name || "Row");
  }
  return { pct, time, notCopied };
}

const isBuiltinBooking = (m) => m?.code === "BOOKING" || m?.auto_complete_on_booking;
export const defaultDueWhen = (m) =>
  isBuiltinBooking(m) || /booking/i.test(m?.name || "") ? "booking" : "stage";

function TowerSection({ row, sec, setSec, templates, meta, projectId }) {
  const sp = row.stage_plan?.id ? row.stage_plan : null;
  if (!sp)
    return (
      <div
        className="rounded-xl border border-warm-200 p-4 text-sm"
        data-testid={`tpp-section-${row.block_code}`}
      >
        <b>{row.block_name}</b> has no stage plan yet —{" "}
        <Link
          to={`/masters/stage-plans?project=${projectId}&block=${row.block_id}`}
          className="underline"
          data-testid={`tpp-create-sp-${row.block_code}`}
        >
          Create stage plan
        </Link>
      </div>
    );
  const total = r2(
    sp.stages.reduce((s, x) => s + num(sec.pct[x.stage_id]), 0) +
      sec.time.reduce((s, t) => s + num(t.percent), 0),
  );
  const applyTpl = (id) => {
    const t = templates.find((x) => x.id === id);
    if (!t) return;
    const c = copyTemplate(t, sp.stages, meta);
    setSec({ ...sec, pct: c.pct, time: c.time, notCopied: c.notCopied });
  };
  return (
    <div
      className="space-y-3 rounded-xl border border-warm-200 p-4"
      data-testid={`tpp-section-${row.block_code}`}
    >
      <div className="grid gap-3 md:grid-cols-[1fr_240px]">
        <label className="block text-sm">
          <span className="label-xs">{row.block_name} — plan name *</span>
          <Input
            value={sec.name}
            onChange={(e) => setSec({ ...sec, name: e.target.value, edited: true })}
            data-testid={`tpp-name-${row.block_code}`}
          />
        </label>
        <label className="block text-sm">
          <span className="label-xs">Copy % from template</span>
          <NativeSelect
            className="input"
            value=""
            onChange={(e) => applyTpl(e.target.value)}
            data-testid={`tpp-copy-${row.block_code}`}
          >
            <option value="">Pick…</option>
            {templates.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </NativeSelect>
        </label>
      </div>
      {sec.notCopied?.length > 0 && (
        <ul
          className="rounded-md bg-amber2-50 px-3 py-2 text-xs"
          data-testid={`tpp-not-copied-${row.block_code}`}
        >
          {sec.notCopied.map((n) => (
            <li key={n}>{n}: Not copied — stage not in this tower's plan</li>
          ))}
        </ul>
      )}
      <table className="w-full text-sm">
        <tbody>
          {sp.stages.map((s, i) => (
            <tr key={s.stage_id} className="border-t border-warm-100">
              <td className="w-8 py-1 text-xs text-txt-muted">{i + 1}</td>
              <td className="py-1">{s.name}</td>
              <td className="py-1 text-xs">
                {isBuiltinBooking(meta[s.stage_id]) ? (
                  <span className="text-txt-muted">Due on booking date</span>
                ) : (
                  <NativeSelect
                    className="input !h-8 !w-auto text-xs"
                    value={sec.due?.[s.stage_id] || defaultDueWhen(meta[s.stage_id] || s)}
                    onChange={(e) =>
                      setSec({ ...sec, due: { ...sec.due, [s.stage_id]: e.target.value } })
                    }
                    aria-label="Due when"
                    data-testid={`tpp-due-${row.block_code}-${i + 1}`}
                  >
                    <option value="booking">Due when: On booking date</option>
                    <option value="stage">Due when: When this stage is completed</option>
                  </NativeSelect>
                )}
              </td>
              <td className="w-28 py-1">
                <Input
                  inputMode="decimal"
                  className="h-8 text-right"
                  value={sec.pct[s.stage_id] ?? ""}
                  onChange={(e) =>
                    setSec({ ...sec, pct: { ...sec.pct, [s.stage_id]: e.target.value } })
                  }
                  data-testid={`tpp-pct-${row.block_code}-${i + 1}`}
                />
              </td>
            </tr>
          ))}
          {sec.time.map((t, i) => (
            <tr key={t.k} className="border-t border-warm-100">
              <td className="py-1 text-xs text-txt-muted">+</td>
              <td className="py-1">
                <Input
                  className="h-8"
                  value={t.name}
                  placeholder="Row name"
                  onChange={(e) =>
                    setSec({
                      ...sec,
                      time: sec.time.map((x, j) => (j === i ? { ...x, name: e.target.value } : x)),
                    })
                  }
                  data-testid={`tpp-time-name-${row.block_code}-${i + 1}`}
                />
              </td>
              <td className="py-1">
                <span className="flex items-center gap-1 text-xs">
                  <Input
                    className="h-8 w-16"
                    inputMode="numeric"
                    value={t.days}
                    onChange={(e) =>
                      setSec({
                        ...sec,
                        time: sec.time.map((x, j) =>
                          j === i ? { ...x, days: e.target.value } : x,
                        ),
                      })
                    }
                    data-testid={`tpp-time-days-${row.block_code}-${i + 1}`}
                  />
                  days after booking
                  <button
                    type="button"
                    className="p-1 text-brick"
                    onClick={() => setSec({ ...sec, time: sec.time.filter((_, j) => j !== i) })}
                    data-testid={`tpp-time-remove-${row.block_code}-${i + 1}`}
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </span>
              </td>
              <td className="py-1">
                <Input
                  className="h-8 text-right"
                  inputMode="decimal"
                  value={t.percent}
                  onChange={(e) =>
                    setSec({
                      ...sec,
                      time: sec.time.map((x, j) =>
                        j === i ? { ...x, percent: e.target.value } : x,
                      ),
                    })
                  }
                  data-testid={`tpp-time-pct-${row.block_code}-${i + 1}`}
                />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="flex items-center justify-between">
        <Button
          variant="quiet"
          size="compact"
          onClick={() =>
            setSec({
              ...sec,
              time: [...sec.time, { k: String(Date.now()), name: "", days: 30, percent: "" }],
            })
          }
          data-testid={`tpp-add-time-${row.block_code}`}
        >
          <Plus className="mr-1 h-3.5 w-3.5" /> N days after booking
        </Button>
        <span
          className={
            total === 100
              ? "text-sm font-semibold text-emerald-700"
              : "text-sm font-semibold text-brick"
          }
          data-testid={`tpp-total-${row.block_code}`}
        >
          Total {total} %
        </span>
      </div>
    </div>
  );
}

function sectionTotal(row, sec) {
  const st = row.stage_plan?.stages || [];
  return r2(
    st.reduce((s, x) => s + num(sec.pct[x.stage_id]), 0) +
      sec.time.reduce((s, t) => s + num(t.percent), 0),
  );
}

function NewPlanForm({ projectId, rows, templates, meta, onClose, onSaved }) {
  const [picked, setPicked] = useState([]);
  const [base, setBase] = useState("CLP");
  const [secs, setSecs] = useState({});
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);
  const toggle = (r) => {
    setPicked((p) =>
      p.includes(r.block_id) ? p.filter((x) => x !== r.block_id) : [...p, r.block_id],
    );
    setSecs((s) =>
      s[r.block_id]
        ? s
        : {
            ...s,
            [r.block_id]: { name: `${r.block_name} – ${base}`, pct: {}, time: [], notCopied: [] },
          },
    );
  };
  const setBaseName = (v) => {
    setBase(v);
    setSecs((s) =>
      Object.fromEntries(
        Object.entries(s).map(([k, x]) => [
          k,
          x.edited ? x : { ...x, name: `${rows.find((r) => r.block_id === k)?.block_name} – ${v}` },
        ]),
      ),
    );
  };
  const chosen = rows.filter((r) => picked.includes(r.block_id));
  const reasons = chosen.flatMap((r) => {
    if (!r.stage_plan?.id) return [`${r.block_name}: create its stage plan first`];
    const sec = secs[r.block_id];
    const t = sectionTotal(r, sec);
    const out = [];
    if (!sec.name.trim()) out.push(`${r.block_name}: type a plan name`);
    if (t !== 100)
      out.push(
        `${r.block_name}: ${t} % — ${t < 100 ? "add" : "remove"} ${r2(Math.abs(100 - t))} %`,
      );
    return out;
  });
  if (!chosen.length) reasons.push("Pick at least one tower");
  const save = async () => {
    setErr(null);
    setBusy(true);
    try {
      const r = await api.post("/tower-payment-plans", {
        project_id: projectId,
        plans: chosen.map((row) => {
          const sec = secs[row.block_id];
          return {
            block_id: row.block_id,
            name: sec.name.trim(),
            rows: row.stage_plan.stages
              .filter((s) => num(sec.pct[s.stage_id]) > 0)
              .map((s) => ({
                stage_id: s.stage_id,
                percent: num(sec.pct[s.stage_id]),
                due_when: sec.due?.[s.stage_id] || defaultDueWhen(meta[s.stage_id] || s),
              })),
            advanced: sec.time
              .filter((t) => num(t.percent) > 0)
              .map((t) => ({
                name: t.name || `${t.days} days after booking`,
                trigger_type: "DAYS_AFTER_BOOKING",
                trigger_days: Number(t.days) || 0,
                percent: num(t.percent),
              })),
          };
        }),
      });
      toast.success(
        `${r.data.created} payment plan${r.data.created === 1 ? "" : "s"} created: ${r.data.items.map((p) => p.name).join(", ")}`,
      );
      onSaved();
    } catch (e) {
      setErr(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="card space-y-4 !p-5" data-testid="tower-payment-plan-form">
      <div className="grid gap-3 md:grid-cols-[1fr_240px]">
        <div>
          <p className="label-xs mb-1">Which towers is this for?</p>
          <div className="flex flex-wrap gap-2" data-testid="tpp-towers">
            {rows.map((r) => (
              <label
                key={r.block_id}
                className="flex cursor-pointer items-center gap-2 rounded-full border border-warm-200 px-3 py-1 text-sm"
              >
                <input
                  type="checkbox"
                  checked={picked.includes(r.block_id)}
                  onChange={() => toggle(r)}
                  data-testid={`tpp-tower-${r.block_code}`}
                />
                {r.block_name}
              </label>
            ))}
          </div>
        </div>
        <label className="block text-sm">
          <span className="label-xs">Plan name (each tower gets its own)</span>
          <Input
            value={base}
            onChange={(e) => setBaseName(e.target.value)}
            data-testid="tpp-base-name"
          />
        </label>
      </div>
      {chosen.map((r) => (
        <TowerSection
          key={r.block_id}
          row={r}
          sec={secs[r.block_id]}
          setSec={(v) => setSecs((s) => ({ ...s, [r.block_id]: v }))}
          templates={templates}
          meta={meta}
          projectId={projectId}
        />
      ))}
      {err && (
        <p className="rounded-md bg-brick-50 px-3 py-2 text-sm text-brick" data-testid="tpp-error">
          {err}
        </p>
      )}
      <div className="flex flex-wrap items-start gap-2">
        <Button
          className="bg-ink-950 hover:bg-ink-800"
          why={reasons.length ? reasons.join(" · ") : undefined}
          disabled={reasons.length > 0 || busy}
          onClick={save}
          data-testid="tpp-save"
        >
          Save {chosen.length > 1 ? `${chosen.length} plans` : "plan"}
        </Button>
        <Button variant="outline" onClick={onClose} data-testid="tpp-cancel">
          Cancel
        </Button>
        <ul className="text-xs text-brick" data-testid="tpp-why">
          {reasons.map((x) => (
            <li key={x}>{x}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}

/** 3P-C: each payment plan belongs to exactly one tower and is built on that tower's own stages. */
export default function TowerPaymentPlans() {
  const { can } = useAuth();
  const [sp] = useSearchParams();
  const { projects, projectId, setProjectId } = useProjectTowers(sp.get("project") || "");
  const { stages } = useStages();
  const meta = useMemo(() => Object.fromEntries(stages.map((s) => [s.id, s])), [stages]);
  const [rows, setRows] = useState(null);
  const [templates, setTemplates] = useState([]);
  const [form, setForm] = useState(false);
  useEffect(() => {
    if (!projectId && projects.length) setProjectId(projects[0].id);
  }, [projects, projectId, setProjectId]);
  const load = useCallback(() => {
    if (!projectId) return;
    api
      .get(`/projects/${projectId}/plans`)
      .then((r) => setRows(r.data.towers))
      .catch((e) => toast.error(errMsg(e)));
  }, [projectId]);
  useEffect(() => {
    load();
    api
      .get("/payment-plan-templates")
      .then((r) => setTemplates(r.data.items))
      .catch(() => {});
  }, [load]);
  return (
    <div className="space-y-5" data-testid="tower-payment-plans">
      <div className="card flex flex-wrap items-end justify-between gap-3 !p-5">
        <div>
          <h1 className="e-title" data-testid="page-title">
            payment plans.
          </h1>
          <p className="text-sm text-txt-secondary">
            Each plan belongs to one tower and bills that tower's own stages.
          </p>
        </div>
        <div className="flex items-end gap-2">
          <NativeSelect
            className="input !w-auto"
            value={projectId}
            onChange={(e) => setProjectId(e.target.value)}
            data-testid="tpp-project"
          >
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </NativeSelect>
          {can("masters.payment_plan.create") && (
            <Button
              className="bg-ink-950 hover:bg-ink-800"
              onClick={() => setForm(true)}
              data-testid="tpp-new"
            >
              New payment plan
            </Button>
          )}
        </div>
      </div>
      {form && rows && (
        <NewPlanForm
          key={projectId}
          projectId={projectId}
          rows={rows}
          templates={templates}
          meta={meta}
          onClose={() => setForm(false)}
          onSaved={() => {
            setForm(false);
            load();
          }}
        />
      )}
      <div className="card divide-y divide-warm-100 !p-5" data-testid="tpp-list">
        {(rows || []).map((r) => (
          <div key={r.block_id} className="py-3" data-testid={`tpp-row-${r.block_code}`}>
            <p className="font-semibold text-ink-950">{r.block_name}</p>
            <ul className="mt-1 space-y-1 text-sm">
              {r.payment_plans.map((p) => (
                <li
                  key={p.id}
                  className="flex flex-wrap items-center gap-2"
                  data-testid={`tpp-plan-${p.id}`}
                >
                  <span>
                    {p.name}
                    {p.is_default && " ★ default"}
                  </span>
                  {p.shared && (
                    <span className="rounded-full bg-warm-100 px-2 text-[11px]">
                      Older shared plan
                    </span>
                  )}
                  <span className="text-xs text-txt-muted">
                    {p.rows.map(([n, pc]) => `${n} ${pc}%`).join(" · ")}
                  </span>
                </li>
              ))}
              {!r.payment_plans.length && <li className="text-txt-muted">No payment plan yet</li>}
            </ul>
          </div>
        ))}
      </div>
      <div className="card !p-5" data-testid="tpp-templates">
        <p className="label-xs">Template — for copying</p>
        <p className="mt-1 text-sm text-txt-secondary">
          {templates.map((t) => t.name).join(" · ") || "None"} ·{" "}
          <Link to="/masters/payment-plan-templates" className="underline">
            Manage templates
          </Link>
        </p>
      </div>
    </div>
  );
}
