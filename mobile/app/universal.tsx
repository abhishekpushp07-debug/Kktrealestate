import { useRouter } from "expo-router";
import { ScrollView, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccent } from "@/src/accents";
import { BAR_SPACE } from "@/src/bar";
import { HEADLINES } from "@/src/cards";
import { Fit } from "@/src/fit";
import { figure, short } from "@/src/format";
import { AccentBubble, GlassDisc, Icon, Spring } from "@/src/kit";
import { Glass, GlassSheen, LiquidBackground } from "@/src/motion";
import { useSession } from "@/src/session";
import { makeStyles, useTheme } from "@/src/theme";
import { Header } from "@/src/ui";

// AP-UI3 (REQ-1454/1455): the Universal hub. It holds the Universal Book report entry today. The book
// downloads need a new server route (pocket OA-BK, then AP-DL); until then it shows one honest line and no
// buttons. `Download` and `downloads` are the slot that list will fill: empty means "not available yet".
type Download = { id: string; title: string; size?: string };
const downloads: Download[] = []; // AP-DL fills this from the server; nothing is invented here

export default function Universal() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { inside } = useSession();
  const acc = useAccent("universal");
  const book = inside.catalog?.reports.find(
    (r) => r.id === "uni-book" && inside.figures[r.id]?.kind !== "hidden",
  );
  return (
    <View style={styles.screen} testID="universal-screen">
      <LiquidBackground still />
      <Header
        title="Universal"
        sub="The Universal Book and, soon, the books to download"
        onBack={() => router.back()}
        testID="universal-header"
      />
      <ScrollView
        contentContainerStyle={[
          styles.body,
          { paddingBottom: BAR_SPACE + insets.bottom + 16 },
        ]}
      >
        <Text style={styles.section}>Report</Text>
        {book ? (
          <BookEntry
            onPress={() =>
              router.push({ pathname: "/report/[id]", params: { id: book.id } })
            }
          />
        ) : (
          <Text style={styles.note}>
            The Universal Book is not open for you.
          </Text>
        )}
        <Text style={styles.section}>Downloads</Text>
        {downloads.length ? (
          downloads.map((d) => (
            <Glass
              key={d.id}
              style={styles.row}
              testID={`universal-download-${d.id}`}
            >
              <Text style={styles.rowTitle}>{d.title}</Text>
            </Glass>
          ))
        ) : (
          <Glass style={styles.soon} testID="universal-downloads-soon">
            <AccentBubble icon="download" tint={acc.pair} size={44} />
            <Text style={styles.soonText}>
              Downloads arrive in the next update
            </Text>
          </Glass>
        )}
      </ScrollView>
    </View>
  );
}

function BookEntry({ onPress }: { onPress: () => void }) {
  const styles = useStyles();
  const { colors } = useTheme();
  const { inside } = useSession();
  const acc = useAccent("universal");
  const h = HEADLINES["uni-book"];
  const f = inside.figures["uni-book"];
  const text = f?.kind === "value" && h ? figure(h.kind, f.value) : "—";
  return (
    <Spring
      onPress={onPress}
      style={styles.entry}
      testID="universal-book-entry"
    >
      <GlassSheen radius={24} blend={acc.blend} accent={acc.a} />
      <View style={styles.entryTop}>
        {acc.glass ? (
          <GlassDisc size={50}>
            <Icon name="books" size={22} color={acc.ink} />
          </GlassDisc>
        ) : (
          <AccentBubble icon="books" tint={acc.pair} />
        )}
        <View style={styles.entryText}>
          <Text style={styles.entryTitle}>Universal Book</Text>
          <Text style={[styles.entryCode, { color: acc.ink }]}>
            UNI-BOOK · open the report
          </Text>
        </View>
        <Icon name="chevron" size={18} color={colors.muted} />
      </View>
      <Fit
        text={text}
        short={
          f?.kind === "value" && typeof f.value === "number"
            ? short(f.value)
            : null
        }
        size={26}
        style={styles.entryFig}
        testID="universal-book-figure"
      />
      <Text style={styles.entryLabel}>{h?.label}</Text>
    </Spring>
  );
}

const useStyles = makeStyles((c) => ({
  screen: { flex: 1, backgroundColor: c.surface },
  body: {
    padding: 16,
    gap: 12,
    width: "100%",
    maxWidth: 760,
    alignSelf: "center",
  },
  section: { color: c.onBg, fontSize: 18, fontWeight: "800", marginTop: 6 },
  note: { color: c.onBgMuted, fontSize: 14 },
  entry: {
    overflow: "hidden",
    padding: 18,
    gap: 6,
    borderRadius: 24,
    backgroundColor: c.glassSolid,
    borderWidth: 1,
    borderColor: c.glassBorder,
    shadowColor: "#EAB308",
    shadowOpacity: 0.22,
    shadowRadius: 16,
    shadowOffset: { width: 0, height: 8 },
    elevation: 4,
  },
  entryTop: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    marginBottom: 6,
  },
  entryText: { flex: 1, gap: 2 },
  entryTitle: { color: c.onGlass, fontSize: 18, fontWeight: "800" },
  entryCode: { fontSize: 12, fontWeight: "800" },
  entryFig: { color: c.onGlass, fontWeight: "800" },
  entryLabel: { color: c.onGlassMuted, fontSize: 12, fontWeight: "600" },
  soon: { flexDirection: "row", alignItems: "center", gap: 14, padding: 18 },
  soonText: { color: c.onGlass, fontSize: 15, fontWeight: "700", flex: 1 },
  row: { padding: 16 },
  rowTitle: { color: c.onGlass, fontSize: 15, fontWeight: "700" },
}));
