// AP-UI7b component demo route — present in development bundles only (the same exclusion as app/lab-write.tsx:
// release bundles are built with dev=false, the require below is dead code and src/lab/LabUi.tsx is dropped).
import { Redirect } from "expo-router";

const LabUi: () => React.JSX.Element | null = __DEV__
  ? // eslint-disable-next-line @typescript-eslint/no-require-imports
    require("@/src/lab/LabUi").default
  : () => <Redirect href="/" />;

export default LabUi;
