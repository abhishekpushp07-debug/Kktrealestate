// AP-BK-r1: KYC for the picked customer's co-applicants (the server keeps KYC files per co-applicant).
import { useEffect, useState } from "react";
import { StyleSheet, Text, View } from "react-native";

import { Glass } from "../motion";
import { useSession } from "../session";
import { Button, Chip } from "../ui";
import { pick, type Picked, uploadKyc } from "./kyc";
import { makeStyles } from "../theme";

type Co = { id: string; name: string };
const KINDS: [string, string][] = [["kyc_pan", "PAN"], ["kyc_aadhaar", "Aadhaar"], ["kyc_other", "Other"]];

export function KycBlock({ customerId }: { customerId: string }) {
  const styles = useStyles();
  const { request } = useSession();
  const [co, setCo] = useState<Co[]>([]);
  useEffect(() => {
    void request<{ co_applicants?: Co[] }>(`/sales/customers/${customerId}`).then((r) => r.ok && setCo((r.data.co_applicants ?? []).filter((x) => x.id)));
  }, [request, customerId]);
  if (!co.length) return null;
  return (
    <View style={styles.wrap} testID="book-kyc">
      <Text style={styles.label}>KYC documents</Text>
      {co.map((c) => <KycRow key={c.id} customerId={customerId} co={c} />)}
    </View>
  );
}

function KycRow({ customerId, co }: { customerId: string; co: Co }) {
  const styles = useStyles();
  const { writer } = useSession();
  const [kind, setKind] = useState("kyc_pan");
  const [state, setState] = useState<{ p?: number; text?: string; last?: Picked } >({});
  const go = async (file: Picked) => {
    const token = writer.token();
    if (!token) return;
    setState({ p: 0, last: file });
    const r = await uploadKyc(customerId, co.id, kind, file, { token, onProgress: (p) => setState((s) => ({ ...s, p })) });
    // Uploaded: the bytes are dropped from memory too; a failure keeps them only for "Try again".
    setState(r.ok ? { text: "Uploaded ✓" } : { text: r.text, last: file });
  };
  const choose = async (from: "camera" | "gallery") => {
    const got = await pick(from);
    if (!got) return;
    if ("error" in got) return setState({ text: got.error });
    await go(got);
  };
  const busy = state.p != null && state.p < 1 && !state.text;
  return (
    <Glass style={styles.box} testID={`book-kyc-${co.id}`}>
      <Text style={styles.glassLabel}>{co.name}</Text>
      <View style={styles.row}>
        {KINDS.map(([k, l]) => <Chip key={k} label={l} active={kind === k} onPress={() => setKind(k)} testID={`book-kyc-${co.id}-${k}`} />)}
      </View>
      <View style={styles.row}>
        <Button label="Camera" kind="quiet" busy={busy} onPress={() => void choose("camera")} testID={`book-kyc-${co.id}-camera`} />
        <Button label="Gallery" kind="quiet" busy={busy} onPress={() => void choose("gallery")} testID={`book-kyc-${co.id}-gallery`} />
      </View>
      {busy && <Text style={styles.value} testID={`book-kyc-${co.id}-progress`}>{`Uploading ${Math.round((state.p ?? 0) * 100)}%`}</Text>}
      {!!state.text && <Text style={styles.value} testID={`book-kyc-${co.id}-note`}>{state.text}</Text>}
      {!!state.text && state.last && <Button label="Try again" kind="quiet" onPress={() => void go(state.last!)} testID={`book-kyc-${co.id}-retry`} />}
    </Glass>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    wrap: { gap: 12 },
    label: { color: c.onBg, fontSize: 15, fontWeight: "800", marginTop: 4 },
    box: { borderRadius: 20, padding: 16, gap: 10 },
    glassLabel: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    value: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    row: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  }),
);
