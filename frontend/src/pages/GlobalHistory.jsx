import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useInfiniteQuery } from "@tanstack/react-query";
import { History, SlidersHorizontal } from "lucide-react";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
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
import { useResetFloor } from "@/components/common/ResetFloor";

// B2 Global history (REQ-911…930): every change and sign-in, newest first, cursor pages, privacy server-side.
export default function GlobalHistory() {
  const { can } = useAuth();
  const [sp, setSp] = useSearchParams();
  const filters = Object.fromEntries(FILTER_KEYS.map((k) => [k, sp.get(k) || undefined]));
  const archive = sp.get("archive") === "1" ? true : undefined;
  const { floor, chip } = useResetFloor(sp, setSp, filters.date_from);
  const params = { ...filters, archive, ...(floor ? { date_from: floor } : {}) };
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
      <Filters opts={opts} filters={filters} archive={!!archive} setFilter={setFilter} />
      {person.length === 1 && person[0] !== "system" && <EmployeeActivity personId={person[0]} />}
      {chip}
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

const useNarrow = () => {
  const q = "(max-width: 639px)";
  const [narrow, setNarrow] = useState(() => window.matchMedia(q).matches);
  useEffect(() => {
    const m = window.matchMedia(q);
    const on = () => setNarrow(m.matches);
    m.addEventListener("change", on);
    return () => m.removeEventListener("change", on);
  }, []);
  return narrow;
};

// REQ-921: on a phone the filters live in a bottom sheet behind "Filters (N)".
function Filters(props) {
  const narrow = useNarrow();
  const [open, setOpen] = useState(false);
  if (!narrow) return <HistoryFilters {...props} />;
  const n = Object.values(props.filters).filter(Boolean).length + (props.archive ? 1 : 0);
  return (
    <>
      <Button
        variant="outline"
        className="h-11 w-full"
        onClick={() => setOpen(true)}
        data-testid="history-filters-open"
      >
        <SlidersHorizontal className="mr-2 h-4 w-4" />
        Filters ({n})
      </Button>
      <Sheet open={open} onOpenChange={setOpen}>
        <SheetContent
          side="bottom"
          className="max-h-[85vh] overflow-y-auto"
          data-testid="history-filters-sheet"
        >
          <SheetHeader>
            <SheetTitle>Filters</SheetTitle>
          </SheetHeader>
          <div className="mt-3">
            <HistoryFilters {...props} />
          </div>
          <Button
            className="mt-3 h-11 w-full"
            onClick={() => setOpen(false)}
            data-testid="history-filters-done"
          >
            Show results
          </Button>
        </SheetContent>
      </Sheet>
    </>
  );
}
