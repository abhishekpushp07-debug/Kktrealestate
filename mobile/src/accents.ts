// AP-UI3: one accent family per section (REQ-1458), carried from its Home tile into its sheet and reports.
// Accents decorate (bubbles, rings, bars, top-edge glows, pills, buttons). Figure text never uses them; labels
// use the `ink` shade of the accent, which keeps ≥ 4.5:1 on the panes of its theme.
import { useTheme } from "./theme";

export type SectionId =
  "money" | "cash" | "sales" | "stock" | "books" | "universal" | "other";

export type Accent = {
  a: string; // gradient start
  b: string; // gradient end
  inkLight: string; // label/pill text on light panes
  inkDark: string; // label/pill text on dark panes
  on: string; // text on the accent fill itself (buttons, badges): ≥ 4.5:1 on both gradient ends
};

// AP-UI4: each section's pastel glass blend (Glass theme), from the reference's iridescent glass.
export const BLENDS: Record<SectionId, [string, string, string]> = {
  money: ["#C8F3E2", "#D5EBFF", "#ECE4FF"], // mint → sky → lavender
  cash: ["#FFDCC6", "#FFD6EA", "#FFF0E2"], // peach → pink
  sales: ["#FFD3EA", "#E6D6FF", "#FFE9F4"], // pink → lilac
  stock: ["#E0CFFF", "#D4DCFF", "#F1E8FF"], // lilac → periwinkle
  books: ["#D0EAFF", "#C9F5E6", "#E8F4FF"], // sky → mint
  universal: ["#FFEBC2", "#FFDCE9", "#EEE2FF"], // peach-gold → pink → lilac
  other: ["#E6E9F5", "#DDE2F2", "#F2F4FA"],
};

export const ACCENTS: Record<SectionId, Accent> = {
  // emerald → teal
  money: {
    a: "#10B981",
    b: "#14B8A6",
    inkLight: "#065F46",
    inkDark: "#6EE7B7",
    on: "#111827",
  },
  // amber → orange
  cash: {
    a: "#F59E0B",
    b: "#F97316",
    inkLight: "#9A3412",
    inkDark: "#FCD34D",
    on: "#111827",
  },
  // coral → pink
  sales: {
    a: "#FB7185",
    b: "#EC4899",
    inkLight: "#9D174D",
    inkDark: "#F9A8D4",
    on: "#111827",
  },
  // violet → indigo (deep enough for white text on the fill)
  stock: {
    a: "#7C3AED",
    b: "#4F46E5",
    inkLight: "#5B21B6",
    inkDark: "#C4B5FD",
    on: "#FFFFFF",
  },
  // sky → cyan
  books: {
    a: "#0EA5E9",
    b: "#06B6D4",
    inkLight: "#075985",
    inkDark: "#7DD3FC",
    on: "#111827",
  },
  // gold → peach
  universal: {
    a: "#EAB308",
    b: "#FDBA74",
    inkLight: "#92400E",
    inkDark: "#FDE68A",
    on: "#111827",
  },
  other: {
    a: "#94A3B8",
    b: "#64748B",
    inkLight: "#334155",
    inkDark: "#CBD5E1",
    on: "#111827",
  },
};

// The 2×3 Home grid (REQ-1452). Universal is the downloads hub; for now it holds the Universal Book entry.
export type Section = {
  id: SectionId;
  name: string;
  icon: string;
  reports: string[];
};
export const SECTIONS: Section[] = [
  {
    id: "money",
    name: "Money",
    icon: "money",
    reports: ["fin-1", "fin-2", "fin-3"],
  },
  { id: "cash", name: "Cash", icon: "cash", reports: ["cash-day"] },
  { id: "sales", name: "Sales", icon: "sales", reports: ["sal-1", "cus-1"] },
  { id: "stock", name: "Stock", icon: "stock", reports: ["inv-1", "prj-1"] },
  {
    id: "books",
    name: "Books",
    icon: "books",
    reports: ["uni-book", "history"],
  },
  {
    id: "universal",
    name: "Downloads", // AP-W1: the hub tile opens the Downloads screen (P19)
    icon: "download",
    reports: ["uni-book"],
  },
];

// A report's own section (Universal is a hub, so UNI-BOOK keeps Books' colour).
export const sectionOf = (reportId: string): SectionId =>
  SECTIONS.find((s) => s.id !== "universal" && s.reports.includes(reportId))
    ?.id ?? "other";

// The orbs' own accents: Collected emerald, Sold violet, Overdue coral, Bookings sky.
export const ORB_ACCENTS: Record<string, [string, string]> = {
  "fin-2": ["#10B981", "#34D399"],
  "prj-1": ["#8B5CF6", "#A78BFA"],
  "fin-3": ["#FB7185", "#F43F5E"],
  "sal-1": ["#38BDF8", "#0EA5E9"],
};

export function useAccent(id: SectionId) {
  const { scheme } = useTheme();
  const x = ACCENTS[id] ?? ACCENTS.other;
  return {
    ...x,
    blend: BLENDS[id] ?? BLENDS.other,
    glass: scheme !== "dark", // the Glass theme (pastel fronts, no solid accent bars)
    pair: [x.a, x.b] as [string, string],
    ink: scheme === "dark" ? x.inkDark : x.inkLight,
  };
}
