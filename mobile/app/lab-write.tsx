// AP-W1 write harness route — present in development bundles only.
// Expo Router has no per-route exclude, so the exclusion is done by the bundler's production configuration:
// every release bundle (APK / IPA / web export) is built with dev=false, where `__DEV__` is the constant `false`.
// The conditional `require` below is then dead code and is removed together with the module it points at, so the
// harness (src/lab/LabWrite.tsx) is not in a release bundle at all; the route left behind is a redirect home.
// Proof: qa/apw1/lab_exclusion.txt (release bundles for android / ios / web searched for the harness).
import { Redirect } from "expo-router";

const LabWrite: () => React.JSX.Element | null = __DEV__
  ? // eslint-disable-next-line @typescript-eslint/no-require-imports
    require("@/src/lab/LabWrite").default
  : () => <Redirect href="/" />;

export default LabWrite;
