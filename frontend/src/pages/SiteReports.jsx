import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { ArrowLeft, ExternalLink, RotateCw, HardHat } from "lucide-react";
import { errMsg } from "@/lib/api";
import { frameHere, freshLink, openInNewTab, useSiteReports } from "@/lib/siteReports";

// SitePe's page runs its own scripts, starts its own session (POST to SitePe) and saves its PDF / Excel files
const SANDBOX = "allow-scripts allow-same-origin allow-forms allow-downloads";

function useFill(ref) {
  const [h, setH] = useState(null);
  useLayoutEffect(() => {
    let raf = 0;
    const fit = () => {
      const top = ref.current?.getBoundingClientRect().top ?? 0;
      setH(Math.max(320, Math.floor(window.innerHeight - top - 12)));
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        const over = document.scrollingElement.scrollHeight - window.innerHeight; // the shell's own padding
        if (over > 0) setH((v) => Math.max(320, v - over));
      });
    };
    fit();
    window.addEventListener("resize", fit);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", fit);
    };
  }, [ref]);
  return h;
}

function Bar({ onReload, busy }) {
  const nav = useNavigate();
  const btn =
    "inline-flex min-h-[40px] items-center gap-1.5 rounded-full px-3.5 text-sm font-semibold transition-colors";
  return (
    <div
      className="flex items-center gap-2 rounded-2xl border border-warm-200 bg-[var(--surface,#fff)] px-2 py-1.5"
      data-testid="site-reports-bar"
    >
      <button
        type="button"
        onClick={() => (window.history.length > 1 ? nav(-1) : nav("/reports"))}
        className={`${btn} text-txt-secondary hover:bg-warm-100`}
        data-testid="site-reports-back"
      >
        <ArrowLeft className="h-4 w-4" /> Back
      </button>
      <span className="mx-1 hidden truncate text-sm font-bold text-ink-950 sm:inline">
        Site Reports
      </span>
      <span className="ml-auto" />
      <button
        type="button"
        onClick={openInNewTab}
        className={`${btn} text-txt-secondary hover:bg-warm-100`}
        data-testid="site-reports-open-tab"
      >
        <ExternalLink className="h-4 w-4" />
        <span className="hidden sm:inline">Open in new tab</span>
        <span className="sm:hidden">New tab</span>
      </button>
      {onReload && (
        <button
          type="button"
          onClick={onReload}
          disabled={busy}
          className={`${btn} bg-ink-950 text-warm-50 hover:opacity-90 disabled:opacity-60`}
          data-testid="site-reports-reload"
        >
          <RotateCw className={`h-4 w-4 ${busy ? "animate-spin" : ""}`} /> Reload
        </button>
      )}
    </div>
  );
}

function Note({ testid, title, line, children }) {
  return (
    <div className="card flex flex-col items-start gap-3 p-6" data-testid={testid}>
      <HardHat className="h-6 w-6 text-txt-muted" />
      <p className="text-base font-bold text-ink-950">{title}</p>
      {line && <p className="text-sm text-txt-secondary">{line}</p>}
      {children}
    </div>
  );
}

function Framed() {
  const box = useRef(null);
  const h = useFill(box);
  const [state, setState] = useState({ url: null, error: null, busy: true, n: 0 });
  const load = useCallback(() => {
    setState((s) => ({ ...s, busy: true, error: null }));
    freshLink()
      .then((url) => setState((s) => ({ url, error: null, busy: false, n: s.n + 1 })))
      .catch((e) =>
        setState((s) => ({
          ...s,
          url: null,
          busy: false,
          error: errMsg(e, "SitePe is not answering. Please try again later."),
        })),
      );
  }, []);
  const started = useRef(false);
  useEffect(() => {
    if (started.current) return; // one link per press, also under React's double effects
    started.current = true;
    load();
  }, [load]);
  return (
    <div className="flex flex-col gap-2" data-testid="site-reports-page">
      <Bar onReload={load} busy={state.busy} />
      <div ref={box} style={{ height: h || undefined }} className="overflow-hidden rounded-2xl">
        {state.error ? (
          <Note testid="site-reports-error" title={state.error} />
        ) : state.url ? (
          <iframe
            key={state.n}
            src={state.url}
            title="Site Reports"
            sandbox={SANDBOX}
            allow="clipboard-write; fullscreen"
            referrerPolicy="no-referrer"
            className="block h-full w-full border-0 bg-white"
            data-testid="site-reports-frame"
          />
        ) : (
          <div className="h-full w-full animate-pulse rounded-2xl bg-warm-100" />
        )}
      </div>
    </div>
  );
}

export default function SiteReports() {
  const { allowed, ready, home } = useSiteReports();
  if (!ready) return <div className="h-96 w-full animate-pulse rounded-2xl bg-warm-100" />;
  if (!home) return <Navigate to="/dashboard" replace />; // other companies: the page does not exist for them
  if (!allowed)
    return (
      <Note
        testid="site-reports-no-access"
        title="Access restricted"
        line="Your role does not include Site Reports. Ask the Owner if you need it."
      />
    );
  if (frameHere()) return <Framed />;
  return (
    <div className="flex flex-col gap-3" data-testid="site-reports-page">
      <Bar />
      <Note
        testid="site-reports-tab-note"
        title="Site Reports opens in a new tab"
        line="SitePe's own page opens in a frame only on billpe.com. Here it opens in a new tab, with a fresh link each time."
      >
        <button
          type="button"
          onClick={openInNewTab}
          className="inline-flex min-h-[44px] items-center gap-2 rounded-full bg-ink-950 px-5 text-sm font-semibold text-warm-50"
          data-testid="site-reports-open"
        >
          <ExternalLink className="h-4 w-4" /> Open Site Reports
        </button>
      </Note>
    </div>
  );
}
