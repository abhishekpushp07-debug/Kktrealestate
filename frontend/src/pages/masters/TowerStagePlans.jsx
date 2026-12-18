import { useCallback, useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/common/EliteInputs";
import { StageOrderEditor, useStages } from "./StagePlanTemplates";
import { useProjectTowers } from "./useProjectTowers";

export const stagePlanLabel = (row) =>
  row.stage_plan?.display_name
    ? `${row.stage_plan.display_name} · ${row.block_name}`
    : `${row.block_name} stage plan`;

function StagePlanForm({ projectId, rows, start, templates, stages, onClose, onSaved }) {
  const [blockId, setBlockId] = useState(start || "");
  const row = rows.find((r) => r.block_id === blockId);
  const existing = row?.stage_plan?.id ? row.stage_plan : null;
  const [name, setName] = useState("");
  const [sel, setSel] = useState([]);
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    setErr(null);
    if (!row) return;
    setName(row.stage_plan?.display_name || `${row.block_name} stage plan`);
    setSel(row.stage_plan?.stages.map((s) => s.stage_id) || []);
  }, [blockId]); // eslint-disable-line react-hooks/exhaustive-deps
  const copyFrom = (v) => {
    const [kind, id] = v.split(":");
    if (kind === "t") setSel(templates.find((t) => t.id === id)?.stage_ids || []);
    if (kind === "b")
      setSel(rows.find((r) => r.block_id === id)?.stage_plan?.stages.map((s) => s.stage_id) || []);
  };
  const save = async () => {
    setErr(null);
    setBusy(true);
    const label = name.trim();
    const plain = label === `${row.block_name} stage plan`; // the default label is not stored as a name
    const body = {
      name: existing ? existing.name : label,
      display_name: plain ? "" : label,
      project_id: projectId,
      block_id: blockId,
      stage_ids: sel,
    };
    try {
      if (existing)
        await api.patch(`/stage-plans/${existing.id}`, { ...body, version: existing.version ?? 1 });
      else await api.post("/stage-plans", body);
      toast.success(`${label} saved`);
      onSaved();
    } catch (e) {
      setErr(
        e?.response?.data?.code === "VERSION_CONFLICT"
          ? "Changed by someone else — reload"
          : errMsg(e),
      );
    } finally {
      setBusy(false);
    }
  };
  const why = !blockId
    ? "Pick a tower"
    : !name.trim()
      ? "Type a name"
      : !sel.length
        ? "Pick at least one stage"
        : null;
  return (
    <div className="card space-y-4 !p-5" data-testid="tower-stage-plan-form">
      <div className="grid gap-3 md:grid-cols-3">
        <label className="block text-sm">
          <span className="label-xs">Tower (one) *</span>
          <NativeSelect
            className="input"
            value={blockId}
            onChange={(e) => setBlockId(e.target.value)}
            data-testid="tsp-tower"
          >
            <option value="">Pick a tower…</option>
            {rows.map((r) => (
              <option key={r.block_id} value={r.block_id}>
                {r.block_name}
              </option>
            ))}
          </NativeSelect>
        </label>
        <label className="block text-sm">
          <span className="label-xs">Copy from (optional)</span>
          <NativeSelect
            className="input"
            value=""
            disabled={!blockId}
            onChange={(e) => copyFrom(e.target.value)}
            data-testid="tsp-copy-from"
          >
            <option value="">Pick…</option>
            <optgroup label="Templates">
              {templates.map((t) => (
                <option key={t.id} value={`t:${t.id}`}>
                  {t.name}
                </option>
              ))}
            </optgroup>
            <optgroup label="Another tower">
              {rows
                .filter((r) => r.block_id !== blockId && r.stage_plan?.stages?.length)
                .map((r) => (
                  <option key={r.block_id} value={`b:${r.block_id}`}>
                    {stagePlanLabel(r)}
                  </option>
                ))}
            </optgroup>
          </NativeSelect>
        </label>
        <label className="block text-sm">
          <span className="label-xs">Name *</span>
          <Input
            value={name}
            onChange={(e) => setName(e.target.value)}
            disabled={!blockId}
            data-testid="tsp-name"
          />
        </label>
      </div>
      {existing && (
        <p className="rounded-md bg-amber2-50 px-3 py-2 text-sm" data-testid="tsp-existing-note">
          {row.block_name} already has a stage plan — editing it
        </p>
      )}
      {blockId && sel.length > 0 && (
        <button
          type="button"
          className="text-xs underline"
          onClick={() => setSel([])}
          data-testid="tsp-clear-all"
        >
          Clear all
        </button>
      )}
      {blockId && <StageOrderEditor stages={stages} value={sel} onChange={setSel} testId="tsp" />}
      {err && (
        <p className="rounded-md bg-brick-50 px-3 py-2 text-sm text-brick" data-testid="tsp-error">
          {err}
        </p>
      )}
      <div className="flex flex-wrap items-center gap-2">
        <Button
          className="bg-ink-950 hover:bg-ink-800"
          why={why || undefined}
          disabled={!!why || busy}
          onClick={save}
          data-testid="tsp-save"
        >
          Save stage plan
        </Button>
        <Button variant="outline" onClick={onClose} data-testid="tsp-cancel">
          Cancel
        </Button>
        {why && (
          <span className="text-xs text-txt-muted" data-testid="tsp-why">
            {why}
          </span>
        )}
      </div>
    </div>
  );
}

/** 3P-B: one stage plan per tower — the same list the Construction screen and billing use. */
export default function TowerStagePlans() {
  const { can } = useAuth();
  const [sp] = useSearchParams();
  const { projects, projectId, setProjectId } = useProjectTowers(sp.get("project") || "");
  const { stages } = useStages();
  const [rows, setRows] = useState(null);
  const [templates, setTemplates] = useState([]);
  const [form, setForm] = useState(sp.get("block") ? { block: sp.get("block") } : null);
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
      .get("/stage-plan-templates")
      .then((r) => setTemplates(r.data.items))
      .catch(() => {});
  }, [load]);
  const canEdit = can("masters.stage_plan.create") && can("masters.stage_plan.edit");
  return (
    <div className="space-y-5" data-testid="tower-stage-plans">
      <div className="card flex flex-wrap items-end justify-between gap-3 !p-5">
        <div>
          <h1 className="e-title" data-testid="page-title">
            stage plans.
          </h1>
          <p className="text-sm text-txt-secondary">
            One per tower — the same stages the Construction screen shows and billing uses.
          </p>
        </div>
        <div className="flex items-end gap-2">
          <NativeSelect
            className="input !w-auto"
            value={projectId}
            onChange={(e) => setProjectId(e.target.value)}
            data-testid="tsp-project"
          >
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </NativeSelect>
          {canEdit && (
            <Button
              className="bg-ink-950 hover:bg-ink-800"
              onClick={() => setForm({})}
              data-testid="tsp-new"
            >
              New stage plan
            </Button>
          )}
        </div>
      </div>
      {form && rows && (
        <StagePlanForm
          key={`${projectId}-${form.block || ""}`}
          projectId={projectId}
          rows={rows}
          start={form.block}
          templates={templates}
          stages={stages}
          onClose={() => setForm(null)}
          onSaved={() => {
            setForm(null);
            load();
          }}
        />
      )}
      <div className="card divide-y divide-warm-100 !p-5" data-testid="tsp-list">
        {(rows || []).map((r) => (
          <div
            key={r.block_id}
            className="flex flex-wrap items-start justify-between gap-2 py-3"
            data-testid={`tsp-row-${r.block_code}`}
          >
            <div className="min-w-0">
              <p className="font-semibold text-ink-950" data-testid={`tsp-label-${r.block_code}`}>
                {r.stage_plan ? stagePlanLabel(r) : `${r.block_name} — no stage plan yet`}
              </p>
              <ol className="mt-1 flex flex-wrap gap-1">
                {(r.stage_plan?.stages || []).map((s, i) => (
                  <li
                    key={s.stage_id}
                    className="rounded-full bg-warm-50 px-2 py-0.5 text-[11px] text-ink-950"
                  >
                    {i + 1}. {s.name}
                  </li>
                ))}
              </ol>
            </div>
            {canEdit && (
              <Button
                variant="soft"
                size="compact"
                onClick={() => setForm({ block: r.block_id })}
                data-testid={`tsp-edit-${r.block_code}`}
              >
                {r.stage_plan?.id ? "Edit" : "Create"}
              </Button>
            )}
          </div>
        ))}
        {rows && !rows.length && (
          <p className="py-3 text-sm text-txt-muted">No towers in this project yet.</p>
        )}
      </div>
      <div className="card !p-5" data-testid="tsp-templates">
        <p className="label-xs">Template — for copying</p>
        <p className="mt-1 text-sm text-txt-secondary">
          {templates.map((t) => t.name).join(" · ") || "None"} ·{" "}
          <Link to="/masters/stage-plan-templates" className="underline">
            Manage templates
          </Link>
        </p>
      </div>
    </div>
  );
}
