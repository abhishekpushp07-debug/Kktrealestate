import DateTimePicker, {
  DateTimePickerAndroid,
} from "@react-native-community/datetimepicker";
import { useState } from "react";
import { Platform } from "react-native";

import { dayText, isoOf, toDate } from "./format";
import { Chip } from "./ui";

export type DateFieldProps = {
  picked: boolean; // the person chose it (else the value is the report\'s own default)
  label: string;
  value: string;
  onChange: (iso: string) => void;
  testID: string;
};

// The phone's own date picker (Android dialog; iOS inline); the chip shows DD MMM YYYY.
export function DateField({
  label,
  value,
  picked,
  onChange,
  testID,
}: DateFieldProps) {
  const [ios, setIos] = useState(false);
  const open = () => {
    if (Platform.OS !== "android") return setIos(true);
    DateTimePickerAndroid.open({
      value: toDate(value),
      mode: "date",
      onChange: (e, d) => e.type === "set" && d && onChange(isoOf(d)),
    });
  };
  return (
    <>
      <Chip
        label={`${label}: ${value ? dayText(value) : "any"}`}
        onPress={open}
        active={picked}
        testID={testID}
      />
      {ios && (
        <DateTimePicker
          value={toDate(value)}
          mode="date"
          display="inline"
          onChange={(e, d) => {
            setIos(false);
            if (e.type === "set" && d) onChange(isoOf(d));
          }}
        />
      )}
    </>
  );
}
