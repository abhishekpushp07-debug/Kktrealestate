import { useState } from "react";
import { type LayoutChangeEvent, Pressable, Text, type TextStyle, View } from "react-native";

import { makeStyles } from "./theme";

// REQ-1415: a figure is never cut off. It shrinks step-wise to fit its box; if it still does not fit, the
// lakh / crore short form shows and a long-press toggles the full value (which then wraps rather than cut).
const STEPS = [1, 0.88, 0.76]; // below this the short form reads better than tiny digits
const CHAR_EM = 0.6; // about one digit's width in em at weight 700

type Props = {
  text: string;
  short?: string | null;
  size: number;
  style?: TextStyle;
  testID?: string;
  full?: string; // the spoken/full figure when the shown text is still counting up
};

export function Fit({ text, short, size, style, testID, full: label }: Props) {
  const [width, setWidth] = useState(0);
  const [full, setFull] = useState(false);
  const styles = useStyles();
  const step = width
    ? STEPS.find((k) => text.length * size * k * CHAR_EM <= width)
    : 1;
  const useShort = !full && step === undefined && !!short;
  const fontSize = size * (useShort ? 1 : (step ?? STEPS[STEPS.length - 1]));
  // AP-Q3: only a figure with a short form is its own (long-press) target; otherwise a tap reaches the card around it.
  // AP-Q5 (REQ-1787): that target is ≥ 44 px tall in its own box (≥ 8 px padding above and below, taken back by a
  // negative margin, so the layout is unchanged), with a testID and a label.
  const Box = short ? Pressable : View;
  const pad = Math.max(8, Math.ceil((44 - fontSize * 1.3) / 2));
  return (
    <Box
      onLayout={(e: LayoutChangeEvent) => setWidth(e.nativeEvent.layout.width)}
      {...(short
        ? {
            onLongPress: () => setFull((f) => !f),
            delayLongPress: 350,
            accessibilityLabel: label ?? text,
            accessibilityHint: "Long-press to switch between the short and the full figure",
            testID: testID ? `${testID}-hold` : undefined,
          }
        : {})}
      style={[styles.box, short && { paddingVertical: pad, marginVertical: -pad }]}
    >
      <Text
        testID={testID}
        accessibilityLabel={label ?? text}
        style={[styles.text, style, { fontSize, lineHeight: fontSize * 1.3 }]}
      >
        {useShort ? short : text}
      </Text>
    </Box>
  );
}

const useStyles = makeStyles((c) => ({
  box: { alignSelf: "stretch" },
  text: {
    color: c.onSurface,
    fontWeight: "700",
    fontVariant: ["tabular-nums"],
  },
}));
