import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useInfiniteQuery } from "@tanstack/react-query";
import { History } from "lucide-react";
import api from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { useAuth } from "@/context/AuthContext";
import { PageHeader, EmptyState } from "@/components/common/Bits";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { HistoryFilters, FILTER_KEYS } from "@/components/history/HistoryFilters";
import { HistoryRow } from "@/components/history/HistoryRow";
import { HistoryDetail } from "@/components/history/HistoryDetail";
import { EmployeeActivity } from "@/components/history/EmployeeActivity";
import { HistoryExport } from "@/components/history/HistoryExport";

// B2 Global history (REQ-911…930): every change and sign-in, newest first, cursor pages, privacy server-side.
export default function GlobalHistory() {
  const { can } = useAuth();
  const [sp, setSp] = useSearchParams();
  const filters = Object.fromEntries(FILTER_KEYS.map((k) => [k, sp.get(k) || undefined]));
  const archive = sp.get("archive") === "1" ? true : undefined;
  const params = { ...filters, archive };
  const setFilter = (k, v) => {
    const n = new URLSearchParams(sp);
    if (v) n.set(k, v);
    else n.delete(k);
    setSp(n, { replace: true });
  };
  const { data: opts } = useFetch("/history/options");
  const { data: count } = useFetch(`/history/count?${new URLSearchParams(clean(params))}`);
  const list = useInfiniteQuery({
    queryKey: ["history", params],
    queryFn: ({ pageParam }) =>
      api
        .get("/history", { params: { ...clean(params), cursor: pageParam, limit: 50 } })
        .then((r) => r.data),
    getNextPageParam: (last) => last.next_cursor || undefined,
    initialPageParam: undefined,
  });
  const [open, setOpen] = useState(null);
  const rows = (list.data?.pages || []).flatMap((p) => p.items);
  const person = (filters.people || "").split(",").filter(Boolean);
  return (
    <div className="space-y-5" data-testid="global-history-page">
      <PageHeader
        title="Global history"
        subtitle="Every change and sign-in across the company — who, what, when, before → after"
        actions={can("admin.history.export") && <HistoryExport filters={clean(params)} />}
        testId="global-history-header"
      />
      <HistoryFilters opts={opts} filters={filters} archive={!!archive} setFilter={setFilter} />
      {person.length === 1 && person[0] !== "system" && <EmployeeActivity personId={person[0]} />}
      <p className="text-xs text-txt-secondary" data-testid="history-count">
        {count
          ? `${count.count.toLocaleString("en-IN")}${count.capped ? "+" : ""} matching entries`
          : " "}
      </p>
      <div className="divide-y rounded-xl border bg-white" data-testid="history-list">
        {list.isLoading && [0, 1, 2, 3].map((i) => <Skeleton key={i} className="m-3 h-14" />)}
        {!list.isLoading && !rows.length && (
          <EmptyState
            icon={History}
            title="Nothing matches"
            description="Try fewer filters or include older (archived) history."
            testId="history-empty"
          />
        )}
        {rows.map((r) => (
          <HistoryRow key={r.id} row={r} onOpen={() => setOpen(r)} />
        ))}
      </div>
      {list.hasNextPage && (
        <Button
          variant="outline"
          onClick={() => list.fetchNextPage()}
          disabled={list.isFetchingNextPage}
          data-testid="history-load-more"
        >
          {list.isFetchingNextPage ? "Loading…" : "Show older"}
        </Button>
      )}
      <HistoryDetail row={open} onClose={() => setOpen(null)} />
    </div>
  );
}

export const clean = (o) =>
  Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined && v !== ""));
