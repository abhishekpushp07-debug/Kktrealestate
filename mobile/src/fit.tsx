import { useState } from "react";
import { Pressable, Text, type TextStyle } from "react-native";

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
  return (
    <Pressable
      onLayout={(e) => setWidth(e.nativeEvent.layout.width)}
      onLongPress={short ? () => setFull((f) => !f) : undefined}
      delayLongPress={350}
      style={styles.box}
    >
      <Text
        testID={testID}
        accessibilityLabel={label ?? text}
        style={[styles.text, style, { fontSize, lineHeight: fontSize * 1.3 }]}
      >
        {useShort ? short : text}
      </Text>
    </Pressable>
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
