import { Link } from "react-router-dom";
import { toast } from "sonner";
import { CheckCircle2, Circle, Rocket, X } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { useFetch } from "@/hooks/useList";

// LR2b: after a Launch reset, the Owner and Admins see "Ready for launch" ticks from real data.
export function LaunchReady() {
  const { user } = useAuth();
  const on = !!user?.launch_reset_at && (user?.lr_card || user?.is_super_admin);
  const { data, reload } = useFetch(on ? "/admin/launch-reset/ready" : null);
  if (!on || !data?.show) return null;
  const dismiss = async () => {
    try {
      await api.post("/admin/launch-reset/ready/dismiss");
      reload();
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  const done = data.items.filter((i) => i.done).length;
  return (
    <section className="card relative mt-4 p-5" data-testid="launch-ready-card">
      <button
        type="button"
        aria-label="Dismiss"
        onClick={dismiss}
        className="absolute right-3 top-3 rounded-full p-2 text-txt-muted hover:bg-warm-100"
        data-testid="launch-ready-dismiss"
      >
        <X size={16} />
      </button>
      <p className="e-caps-gold flex items-center gap-2">
        <Rocket size={14} /> Ready for launch
      </p>
      <p className="mt-1 text-xs text-txt-muted" data-testid="launch-ready-progress">
        {done} of {data.items.length} done
      </p>
      <div className="mt-3 grid gap-1 md:grid-cols-2">
        {data.items.map((i) => (
          <Link
            key={i.key}
            to={i.to}
            className="flex min-h-[44px] items-center gap-3 rounded-xl px-3 text-sm font-semibold text-ink-950 hover:bg-warm-100"
            data-testid={`launch-ready-${i.key}`}
            data-done={i.done ? "true" : "false"}
          >
            {i.done ? (
              <CheckCircle2 size={18} className="text-emerald-600" aria-label="Done" />
            ) : (
              <Circle size={18} className="text-txt-muted" aria-label="To do" />
            )}
            {i.label}
          </Link>
        ))}
      </div>
    </section>
  );
}
