import { useFetch } from "@/hooks/useList";
import { Skeleton } from "@/components/ui/skeleton";
import { personTag } from "./HistoryRow";

// B2b REQ-928: one person's last sign-in and change counts (today / week / month by module); the list below is their timeline.
export function EmployeeActivity({ personId }) {
  const { data } = useFetch(`/history/people/${personId}/activity`);
  if (!data) return <Skeleton className="h-28" />;
  return (
    <section className="rounded-xl border bg-white p-4" data-testid="employee-activity">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-base font-semibold" data-testid="employee-activity-person">
          Employee activity · {personTag(data.person)}
        </h2>
        <span className="text-xs text-txt-secondary" data-testid="employee-activity-last-sign-in">
          Last sign-in:{" "}
          {data.last_sign_in
            ? `${data.last_sign_in.at_ist} · ${data.last_sign_in.device} · ${data.last_sign_in.ip}`
            : "none recorded"}
        </span>
      </div>
      <div className="mt-3 grid gap-3 sm:grid-cols-3">
        {[
          ["today", "Today"],
          ["week", "This week"],
          ["month", "This month"],
        ].map(([k, l]) => (
          <div
            key={k}
            className="rounded-lg bg-ink-50/60 p-3"
            data-testid={`employee-activity-${k}`}
          >
            <div className="text-xs text-txt-secondary">{l}</div>
            <div className="text-2xl font-semibold" data-testid={`employee-activity-${k}-total`}>
              {data.counts[k].total}
            </div>
            <ul className="mt-1 space-y-0.5 text-xs">
              {Object.entries(data.counts[k].by_module)
                .slice(0, 5)
                .map(([m, n]) => (
                  <li key={m} className="flex justify-between">
                    <span>{m}</span>
                    <span>{n}</span>
                  </li>
                ))}
            </ul>
          </div>
        ))}
      </div>
    </section>
  );
}
