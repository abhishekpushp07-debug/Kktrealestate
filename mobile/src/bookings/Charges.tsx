// AP-LC: the booking's other charges (the website's charges table, from the booking read) with "Raise this charge" on a
// line not yet billed, on an Active booking, when /me rights has finance.demand.create (the owner-app route's right).
import { StyleSheet, Text, View } from "react-native";

import { money } from "../format";
import { Glass } from "../motion";
import { makeStyles } from "../theme";
import { Button } from "../ui";

type Json = Record<string, unknown>;
const n = (v: unknown) => (typeof v === "number" ? v : 0);

export function Charges(p: { b: Json; rights: string[]; open: (line: string) => void }) {
  const styles = useStyles();
  const lines = (p.b.other_charges as Json[] | undefined) ?? [];
  const can = p.b.status === "Active" && p.rights.includes("finance.demand.create");
  return (
    <Glass style={styles.box} testID="booking-charges">
      <Text style={styles.title}>Other charges</Text>
      {!lines.length && <Text style={styles.muted}>No other charges.</Text>}
      {lines.map((l) => {
        const id = String(l.line_id);
        return (
          <View key={id} style={styles.row} testID={`booking-charge-${id}`}>
            <Text style={styles.k}>{String(l.name)}</Text>
            <Text style={styles.muted}>
              {`Total ${money(n(l.total_paise))} · billed ${money(n(l.demanded_paise))} · paid ${money(n(l.paid_paise))} · ${String(l.demand_at ?? "").replace("_", " ")}`}
            </Text>
            {!l.demanded_at && can && <Button label="Raise this charge" kind="quiet" onPress={() => p.open(id)} testID={`booking-charge-raise-${id}`} />}
          </View>
        );
      })}
    </Glass>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    box: { borderRadius: 20, padding: 16, gap: 8 },
    title: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    row: { gap: 4, paddingVertical: 8, borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: c.ringTrack },
    k: { color: c.onGlass, fontSize: 14, fontWeight: "800" },
    muted: { color: c.onGlassMuted, fontSize: 12, fontWeight: "600" },
  }),
);
