import { useState } from "react";
import { Link } from "react-router-dom";
import { Building2, CheckCircle2, Share2, UserPlus, X } from "lucide-react";
import { toast } from "sonner";
import { useAuth } from "@/context/AuthContext";
import { useFetch } from "@/hooks/useList";

const KEY = "kkt.getting-started.closed";

export function GettingStarted() {
  const { user, company } = useAuth();
  const [closed, setClosed] = useState(() => localStorage.getItem(KEY) === user?.id);
  const on = user?.is_company_owner && !closed;
  const { data: pj } = useFetch(on ? "/projects?page_size=1" : null);
  const { data: us } = useFetch(on ? "/users?page_size=1" : null);
  if (!on) return null;
  const hasProject = (pj?.total ?? pj?.items?.length ?? 0) > 0;
  const hasStaff = (us?.total ?? us?.items?.length ?? 0) > 1; // the Owner is the first user
  const code = company?.company_code || "";
  const copy = () => {
    navigator.clipboard?.writeText(code).catch(() => {});
    toast.success(`Company code ${code} copied`);
  };
  const row =
    "flex min-h-[48px] items-center gap-3 rounded-xl px-3 text-sm font-semibold text-ink-950 hover:bg-warm-100";
  return (
    <section className="card relative mt-4 p-5" data-testid="getting-started-card">
      <button
        type="button"
        aria-label="Close"
        onClick={() => (localStorage.setItem(KEY, user.id), setClosed(true))}
        className="absolute right-3 top-3 rounded-full p-2 text-txt-muted hover:bg-warm-100"
        data-testid="getting-started-close"
      >
        <X size={16} />
      </button>
      <p className="e-caps-gold">Getting started</p>
      <div className="mt-3 grid gap-1 md:grid-cols-3">
        <Link
          to={hasProject ? "/projects" : "/projects?new=1"}
          className={row}
          data-testid="getting-started-project"
          data-done={hasProject ? "true" : "false"}
        >
          <Tick done={hasProject} icon={Building2} />{" "}
          {hasProject ? "Projects added" : "Add your first project"}
        </Link>
        <button type="button" onClick={copy} className={row} data-testid="getting-started-code">
          <Share2 size={18} /> Share your company code {code} with staff
        </button>
        <Link
          to="/users"
          className={row}
          data-testid="getting-started-staff"
          data-done={hasStaff ? "true" : "false"}
        >
          <Tick done={hasStaff} icon={UserPlus} />{" "}
          {hasStaff ? "Staff added" : "Invite or approve staff"}
        </Link>
      </div>
    </section>
  );
}

function Tick({ done, icon: Icon }) {
  return done ? (
    <CheckCircle2 size={18} className="text-emerald-600" aria-label="Done" />
  ) : (
    <Icon size={18} />
  );
}
