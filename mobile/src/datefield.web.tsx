import { View } from "react-native";

import type { DateFieldProps } from "./datefield";
import { dayText } from "./format";
import { makeStyles } from "./theme";
import { Chip } from "./ui";

// Web preview only: the browser's own date picker under the same chip (an invisible <input type="date"> on top).
export function DateField({
  label,
  value,
  picked,
  onChange,
  testID,
}: DateFieldProps) {
  const styles = useStyles();
  return (
    <View style={styles.wrap}>
      <Chip
        label={`${label}: ${value ? dayText(value) : "any"}`}
        onPress={() => undefined}
        active={picked}
        testID={testID}
      />
      <input
        type="date"
        data-testid={`${testID}-input`}
        value={value}
        onChange={(e) => e.target.value && onChange(e.target.value)}
        style={{
          position: "absolute",
          inset: 0,
          opacity: 0,
          cursor: "pointer",
          width: "100%",
          height: "100%",
        }}
      />
    </View>
  );
}

const useStyles = makeStyles(() => ({ wrap: { position: "relative" } }));
