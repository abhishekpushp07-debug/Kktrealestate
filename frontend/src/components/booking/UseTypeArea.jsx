import { useState } from "react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";

/** 3D REQ-610: the flat has no saleable area → one click copies the flat type's, else a correct message + link. */
export function UseTypeArea({ flat, cost, onSaved, className }) {
  const { can } = useAuth();
  const [busy, setBusy] = useState(false);
  const area = cost?.type_saleable_sqft;
  const use = async () => {
    setBusy(true);
    try {
      await api.patch(`/flats/${flat.id}`, { saleable_sqft: area });
      toast.success(
        `${flat.flat_number}: saleable area set to ${area.toLocaleString("en-IN")} sq ft`,
      );
      onSaved?.();
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  if (area && can("masters.flat.edit"))
    return (
      <div className={className} data-testid="wiz-price-no-area">
        <p>{flat.flat_number} has no saleable area yet.</p>
        <Button
          size="compact"
          className="mt-2 bg-ink-950 hover:bg-ink-800"
          disabled={busy}
          onClick={use}
          data-testid="wiz-use-type-area"
        >
          Use the flat type&apos;s saleable area ({area.toLocaleString("en-IN")} sq ft)
        </Button>
      </div>
    );
  return (
    <p className={className} data-testid="wiz-price-no-area">
      {area
        ? `${flat.flat_number} has no saleable area — ask Accounts or the Owner to set it`
        : "Saleable area missing — set it for this flat"}{" "}
      ·{" "}
      <Link to={`/flats/${flat.id}?edit=area`} className="underline" data-testid="wiz-area-link">
        Set this flat&apos;s area
      </Link>
    </p>
  );
}
