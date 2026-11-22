import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { toast } from "sonner";
import { Download, FileSpreadsheet, FileText, Save, Trash2 } from "lucide-react";
import api, { BASE_PATH } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/common/EliteInputs";
import { DateInput } from "@/components/common/DateInput";
import { Section, setScale } from "@/components/universal/Sections";
import { Report4, Ties } from "@/components/universal/Reports4";
import "@/styles/universal.css";

const REPORTS = [
  ["company-summary", "Company summary"],
  ["tower-complete", "Tower complete"],
  ["dues-list", "Payment dues list"],
  ["method-analysis", "Payment method analysis"],
];

function Filters({ meta, f, setF }) {
  const o = meta.options;
  const one = (k) => (e) => setF({ ...f, [k]: e.target.value ? [e.target.value] : undefined });
  const towers = o.towers.filter((t) => !f.projects?.length || f.projects.includes(t.project_id));
  return (
    <div className="grid gap-3 md:grid-cols-4 xl:grid-cols-9" data-testid="u-filters">
      <NativeSelect
        className="input"
        value={f.projects?.[0] || ""}
        onChange={one("projects")}
        data-testid="u-f-project"
      >
        <option value="">All projects</option>
        {o.projects.map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.towers?.[0] || ""}
        onChange={one("towers")}
        data-testid="u-f-tower"
      >
        <option value="">All towers</option>
        {towers.map((t) => (
          <option key={t.id} value={t.id}>
            {t.name}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.customer_type?.[0] || ""}
        onChange={one("customer_type")}
        data-testid="u-f-type"
      >
        <option value="">Regular + Family</option>
        <option value="Regular">Regular only</option>
        <option value="Family">Family only</option>
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.flat_types?.[0] || ""}
        onChange={one("flat_types")}
        data-testid="u-f-flattype"
      >
        <option value="">Every flat type</option>
        {(o.flat_types || []).map((t) => (
          <option key={t}>{t}</option>
        ))}
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.methods?.[0] || ""}
        onChange={one("methods")}
        data-testid="u-f-method"
      >
        <option value="">Every method</option>
        {o.methods.map((m) => (
          <option key={m}>{m}</option>
        ))}
      </NativeSelect>
      <Input
        placeholder="Due above ₹"
        type="number"
        value={f.due_above || ""}
        onChange={(e) => setF({ ...f, due_above: e.target.value || undefined })}
        data-testid="u-f-due-above"
      />
      <Input
        placeholder="Overdue > days"
        type="number"
        value={f.overdue_days || ""}
        onChange={(e) => setF({ ...f, overdue_days: e.target.value || undefined })}
        data-testid="u-f-overdue"
      />
      <DateInput
        value={f.receipt_from || ""}
        onChange={(e) => setF({ ...f, receipt_from: e.target.value || undefined })}
      />
      <DateInput
        value={f.receipt_to || ""}
        onChange={(e) => setF({ ...f, receipt_to: e.target.value || undefined })}
      />
      <label className="flex items-center gap-2 text-sm">
        <input
          type="checkbox"
          checked={!!f.include_cancelled}
          onChange={(e) => setF({ ...f, include_cancelled: e.target.checked || undefined })}
          data-testid="u-f-cancelled"
        />
        Include cancelled
      </label>
    </div>
  );
}

const COMPARE = [
  ["", "No comparison"],
  ["last_month", "Last month"],
  ["last_quarter", "Last quarter"],
  ["last_fy", "Last FY"],
  ["custom", "Custom date"],
];
const SCALES = [
  ["", "Auto"],
  ["cr", "₹ Cr"],
  ["l", "₹ L"],
  ["exact", "Exact"],
];

function CompareScale({ f, setF }) {
  const put = (k, v) => setF({ ...f, [k]: v || undefined });
  return (
    <div className="flex flex-wrap items-center gap-2 text-sm" data-testid="u-compare-scale">
      <span className="text-xs uppercase tracking-wider text-[var(--u-muted)]">Compare with</span>
      {COMPARE.map(([k, t]) => (
        <button
          key={k || "none"}
          type="button"
          className="u-chip"
          data-on={(f.compare || "") === k}
          onClick={() =>
            setF({
              ...f,
              compare: k || undefined,
              compare_date: k === "custom" ? f.compare_date : undefined,
            })
          }
          data-testid={`u-compare-${k || "none"}`}
        >
          {t}
        </button>
      ))}
      {f.compare === "custom" && (
        <Input
          type="date"
          className="w-40"
          value={f.compare_date || ""}
          onChange={(e) => put("compare_date", e.target.value)}
          data-testid="u-compare-date"
        />
      )}
      <span className="ml-4 text-xs uppercase tracking-wider text-[var(--u-muted)]">Amounts</span>
      {SCALES.map(([k, t]) => (
        <button
          key={k || "auto"}
          type="button"
          className="u-chip"
          data-on={(f.scale || "") === k}
          onClick={() => put("scale", k)}
          data-testid={`u-scale-${k || "auto"}`}
        >
          {t}
        </button>
      ))}
    </div>
  );
}

function BookButtons({ f, keys, preset }) {
  const [job, setJob] = useState(null);
  useEffect(() => {
    if (!job || job.status !== "running") return undefined;
    const t = setInterval(async () => {
      const { data } = await api.get(`/universal/books/${job.id}`);
      setJob(data);
      if (data.status === "stopped") toast.error(data.message);
    }, 1200);
    return () => clearInterval(t);
  }, [job]);
  const start = async (format) => {
    try {
      const { data } = await api.post("/universal/books", {
        filters: f,
        sections: keys,
        preset,
        format,
      });
      setJob(data);
    } catch (e) {
      toast.error(e?.response?.data?.detail || "Could not start the book");
    }
  };
  // a fresh signed 10-minute link each click (a plain href carries no Bearer token)
  const download = async () => {
    try {
      const { data } = await api.get(`/universal/books/${job.id}`);
      window.location.assign(`${BASE_PATH}${data.download_url}`);
    } catch {
      toast.error("The book has expired — build it again");
    }
  };
  return (
    <div className="flex flex-wrap items-center gap-2" data-testid="u-book">
      <Button onClick={() => start("pdf")} data-testid="u-book-pdf">
        <FileText className="mr-1 h-4 w-4" /> PDF book
      </Button>
      <Button variant="outline" onClick={() => start("xlsx")} data-testid="u-book-xlsx">
        <FileSpreadsheet className="mr-1 h-4 w-4" /> Excel workbook
      </Button>
      {job?.status === "running" && (
        <span className="text-sm" data-testid="u-book-progress">
          Building {job.title}… {job.progress}%
        </span>
      )}
      {job?.status === "done" && (
        <button
          type="button"
          className="u-chip inline-flex items-center gap-1"
          onClick={download}
          data-testid="u-book-download"
        >
          <Download className="h-3.5 w-3.5" /> {job.title} ·{" "}
          {job.pages ? `${job.pages} pages · ` : ""}
          {Math.round((job.bytes || 0) / 1024)} KB
        </button>
      )}
      {job?.status === "stopped" && (
        <span className="text-sm text-red-700">Build stopped — try again</span>
      )}
    </div>
  );
}

function Views({ f, keys, preset, load }) {
  const { data, reload } = useFetch("/universal/views");
  const [name, setName] = useState("");
  const save = async () => {
    await api.post("/universal/views", { name, filters: f, sections: keys, preset });
    setName("");
    reload();
    toast.success("View saved");
  };
  return (
    <div className="flex flex-wrap items-center gap-2" data-testid="u-views">
      {(data?.items || []).map((v) => (
        <span key={v.id} className="u-chip inline-flex items-center gap-1">
          <button type="button" onClick={() => load(v)} data-testid={`u-view-${v.id}`}>
            {v.name}
          </button>
          <button
            type="button"
            aria-label="Delete view"
            onClick={async () => {
              await api.delete(`/universal/views/${v.id}`);
              reload();
            }}
            data-testid={`u-view-del-${v.id}`}
          >
            <Trash2 className="h-3 w-3" />
          </button>
        </span>
      ))}
      <Input
        className="w-44"
        placeholder="Save this view as…"
        value={name}
        onChange={(e) => setName(e.target.value)}
        data-testid="u-view-name"
      />
      <Button
        size="sm"
        variant="outline"
        why={"Name the view first"}
        disabled={!name.trim()}
        onClick={save}
        data-testid="u-view-save"
      >
        <Save className="mr-1 h-3.5 w-3.5" /> Save
      </Button>
    </div>
  );
}

export default function Universal() {
  const [sp, setSp] = useSearchParams();
  const { data: meta } = useFetch("/universal/meta");
  const [f, setF] = useState({});
  const [preset, setPreset] = useState(sp.get("preset") || "project");
  const [keys, setKeys] = useState(null);
  const [out, setOut] = useState(null);
  const [busy, setBusy] = useState(false);
  const report = sp.get("report");
  const sel = useMemo(() => keys || meta?.presets?.[preset]?.sections || [], [keys, meta, preset]);
  useEffect(() => {
    if (!meta || report) return;
    setBusy(true);
    api
      .post("/universal/run", { filters: f, sections: sel, preset: keys ? null : preset })
      .then((r) => setOut(r.data))
      .catch(() => toast.error("Could not load the report"))
      .finally(() => setBusy(false));
  }, [meta, f, sel, report, keys, preset]);
  setScale(f.scale);
  if (!meta) return <div className="p-8 text-sm">Loading…</div>;
  const labels = Object.fromEntries(meta.sections.map((s) => [s.key, s.label]));
  const toggle = (k) => setKeys(sel.includes(k) ? sel.filter((x) => x !== k) : [...sel, k]);
  const allOk = out?.ties?.every((t) => t.ok);
  return (
    <div className="u-wrap space-y-6" data-testid="universal-page">
      <header className="u-hero">
        <p className="text-xs uppercase tracking-[0.2em] text-[var(--u-muted)]">
          Universal reports
        </p>
        <h1 className="u-title" data-testid="page-title">
          The whole business, one book.
        </h1>
        <p className="mt-2 text-sm" data-testid="u-scope">
          {out?.code && !report && (
            <span className="u-code" data-testid="u-code">
              {out.code} ·{" "}
            </span>
          )}
          {out?.scope || (report ? "The same figures as the book, one report at a time" : "…")}{" "}
          {out && (
            <span className={allOk ? "u-ties" : "text-red-700"} data-testid="u-ties">
              · {allOk ? "Ties to ledger ✓" : "A check does not tie — see Data quality"}
            </span>
          )}
          {out?.ms != null && <span className="text-[var(--u-muted)]"> · {out.ms} ms</span>}
        </p>
        <div className="mt-5 flex flex-wrap gap-2" data-testid="u-tabs">
          <button
            type="button"
            className="u-chip"
            data-on={!report}
            onClick={() => setSp({})}
            data-testid="u-tab-builder"
          >
            Builder
          </button>
          {REPORTS.map(([k, t]) => (
            <button
              key={k}
              type="button"
              className="u-chip"
              data-on={report === k}
              onClick={() => setSp({ report: k })}
              data-testid={`u-tab-${k}`}
            >
              {t}
            </button>
          ))}
        </div>
      </header>
      <section className="u-card space-y-4" data-testid="u-builder">
        <Filters meta={meta} f={f} setF={setF} />
        <CompareScale f={f} setF={setF} />
        {!report && (
          <>
            <div className="flex flex-wrap gap-2" data-testid="u-presets">
              {Object.entries(meta.presets).map(([k, p]) => (
                <button
                  key={k}
                  type="button"
                  className="u-chip"
                  data-on={preset === k && !keys}
                  onClick={() => {
                    setPreset(k);
                    setKeys(null);
                  }}
                  data-testid={`u-preset-${k}`}
                >
                  {p.title}
                </button>
              ))}
            </div>
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <button
                type="button"
                className="u-chip"
                onClick={() => setKeys(meta.sections.map((s) => s.key))}
                data-testid="u-select-all"
              >
                Select all
              </button>
              <button
                type="button"
                className="u-chip"
                onClick={() => setKeys([])}
                data-testid="u-select-none"
              >
                Clear
              </button>
              <button
                type="button"
                className="u-chip"
                data-on
                onClick={() =>
                  document.getElementById("u-results")?.scrollIntoView({ behavior: "smooth" })
                }
                data-testid="u-open-on-screen"
              >
                Open on screen
              </button>
              <span className="text-[var(--u-muted)]">
                The sections below update as you choose.
              </span>
            </div>
            <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm" data-testid="u-sections">
              {meta.sections.map((s) => (
                <label key={s.key} className="flex items-center gap-1.5">
                  <input
                    type="checkbox"
                    checked={sel.includes(s.key)}
                    onChange={() => toggle(s.key)}
                    data-testid={`u-sec-${s.key}`}
                  />
                  {s.label}
                </label>
              ))}
            </div>
            <p className="text-xs text-[var(--u-muted)]">
              Not offered yet: {meta.not_offered.join(", ")}.{" "}
              {out?.estimate &&
                `Book ≈ ${out.estimate.pages} pages, about ${out.estimate.seconds} s.`}
            </p>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <BookButtons f={f} keys={sel} preset={keys ? null : preset} />
              <Views
                f={f}
                keys={sel}
                preset={keys ? null : preset}
                load={(v) => {
                  setF(v.filters || {});
                  if (v.preset) {
                    setPreset(v.preset);
                    setKeys(null);
                  } else setKeys(v.sections);
                }}
              />
            </div>
          </>
        )}
      </section>
      {report ? (
        <Report4 k={report} f={f} title={REPORTS.find((r) => r[0] === report)?.[1]} />
      ) : (
        <div
          id="u-results"
          className={`space-y-6 ${busy ? "opacity-60" : ""}`}
          data-testid="u-results"
        >
          {out &&
            meta.sections.map((s) =>
              s.key === "checks" ? (
                sel.includes("checks") && <Ties key="checks" ties={out.ties} />
              ) : out.sections?.[s.key] ? (
                <Section
                  key={s.key}
                  k={s.key}
                  x={out.sections[s.key]}
                  label={labels[s.key]}
                  f={f}
                />
              ) : null,
            )}
        </div>
      )}
    </div>
  );
}
