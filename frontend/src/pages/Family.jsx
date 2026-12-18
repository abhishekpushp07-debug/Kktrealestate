import { useState } from "react";
import { toast } from "sonner";
import { HeartHandshake, Search, UserMinus, UserPlus } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { useAuth } from "@/context/AuthContext";
import { Card } from "@/components/v2";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { fmtDate } from "@/lib/format";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";

/** R0-A REQ-472/473: Family (related-party customers) — list, search any customer, add / remove with a note. */
export default function FamilyPage() {
  const { can } = useAuth();
  const { data, reload } = useFetch("/family");
  const [q, setQ] = useState("");
  const [hits, setHits] = useState(null);
  const [note, setNote] = useState("");
  const [confirm, setConfirm] = useState(null);
  const [who, setWho] = useState("");
  const edit = can("finance.family.edit");
  const search = async (e) => {
    e.preventDefault();
    if (q.trim().length < 2) return;
    try {
      setHits((await api.get("/family/search", { params: { q } })).data.items);
    } catch (err) {
      toast.error(errMsg(err));
    }
  };
  const add = async (c) => {
    try {
      await api.post("/family", { customer_id: c.id, note: note || null });
      toast.success(`${c.full_name} added to Family`);
      setHits((h) => h.map((x) => (x.id === c.id ? { ...x, is_family: true } : x)));
      setNote("");
      reload();
    } catch (err) {
      toast.error(errMsg(err));
    }
  };
  const remove = async (m) => {
    try {
      await api.delete(`/family/${m.customer_id}`);
      toast.success(`${m.name} removed from Family`);
      reload();
    } catch (err) {
      toast.error(errMsg(err));
    }
  };
  const items = data?.items || [];
  return (
    <div className="space-y-4" data-testid="family-page">
      <header>
        <h1 className="flex items-center gap-2 font-display text-2xl font-semibold">
          <HeartHandshake className="h-6 w-6 text-gold" /> Family
        </h1>
        <p className="text-sm text-txt-muted">
          Customers who are family. Reports can show or hide their bookings and money; nothing else
          changes.
        </p>
      </header>
      {edit && (
        <Card testId="family-add-card">
          <form onSubmit={search} className="flex flex-wrap items-center gap-2">
            <Input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search name, phone, customer code, booking or flat"
              className="max-w-md"
              data-testid="family-search-input"
            />
            <Input
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="Note (optional), e.g. owner's brother"
              className="max-w-xs"
              data-testid="family-note-input"
            />
            <Button type="submit" data-testid="family-search-btn">
              <Search className="mr-1 h-4 w-4" /> Search
            </Button>
          </form>
          {hits && (
            <ul className="mt-3 divide-y divide-line" data-testid="family-search-results">
              {hits.length === 0 && (
                <li className="py-2 text-sm text-txt-muted">No customer found</li>
              )}
              {hits.map((c) => (
                <li key={c.id} className="flex items-center justify-between py-2 text-sm">
                  <span>
                    <b>{c.full_name}</b> · {c.phone} · {c.customer_code}
                    {c.bookings.map((b) => ` · ${b.booking_number} (${b.flat})`).join("")}
                  </span>
                  {c.is_family ? (
                    <span className="text-xs text-emerald-700">Already in Family</span>
                  ) : (
                    <Button size="sm" onClick={() => add(c)} data-testid={`family-add-${c.id}`}>
                      <UserPlus className="mr-1 h-4 w-4" /> Add to Family
                    </Button>
                  )}
                </li>
              ))}
            </ul>
          )}
        </Card>
      )}
      <Card className="!p-0" testId="family-list">
        <table className="w-full text-sm">
          <thead className="bg-surface-2 text-left text-xs uppercase text-txt-muted">
            <tr>
              <th className="px-3 py-2">Name</th>
              <th className="px-3 py-2">Phone</th>
              <th className="px-3 py-2">Bookings</th>
              <th className="px-3 py-2">Note</th>
              <th className="px-3 py-2">Added</th>
              <th className="px-3 py-2" />
            </tr>
          </thead>
          <tbody>
            {items.length === 0 && (
              <tr>
                <td
                  colSpan={6}
                  className="px-3 py-6 text-center text-txt-muted"
                  data-testid="family-empty"
                >
                  No family members yet
                </td>
              </tr>
            )}
            {items.map((m) => (
              <tr
                key={m.customer_id}
                className="border-t border-line"
                data-testid={`family-row-${m.customer_id}`}
              >
                <td className="px-3 py-2 font-medium">{m.name}</td>
                <td className="px-3 py-2">{m.phone}</td>
                <td className="px-3 py-2">
                  {m.bookings.map((b) => `${b.booking_number} · ${b.flat}`).join(", ") || "—"}
                </td>
                <td className="px-3 py-2">{m.note || "—"}</td>
                <td className="px-3 py-2 text-xs text-txt-muted">
                  {fmtDate(m.added_at)} · {m.added_by_name}
                </td>
                <td className="px-3 py-2 text-right">
                  {edit && (
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => {
                        setWho(m.name);
                        setConfirm(m);
                      }}
                      data-testid={`family-remove-${m.customer_id}`}
                    >
                      <UserMinus className="h-4 w-4" />
                    </Button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
      <AlertDialog open={!!confirm} onOpenChange={(o) => !o && setConfirm(null)}>
        <AlertDialogContent data-testid="family-remove-dialog">
          <AlertDialogHeader>
            <AlertDialogTitle>Remove {who} from Family?</AlertDialogTitle>
            <AlertDialogDescription>
              Their bookings and money stay as they are; reports will stop treating them as family.
              The history keeps this change.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel data-testid="family-remove-cancel">Keep</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                remove(confirm);
                setConfirm(null);
              }}
              data-testid="family-remove-confirm"
            >
              Remove
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
