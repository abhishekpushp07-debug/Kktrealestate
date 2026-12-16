import { useRouter } from "expo-router";

import { VARIANT } from "@/src/config";
import { Cover } from "@/src/cover";
import { useSession } from "@/src/session";
import { StoreLogin, StorePin, StoreShield } from "@/src/store";

export default function CoverScreen() {
  const { phase, unlock } = useSession();
  const router = useRouter();
  // AP-V Store (REQ-1467/1468): the honest KKT login and a visible PIN pad, with the same session calls.
  if (VARIANT === "store") {
    if (phase === "linked") return <StorePin onPin={unlock} />;
    if (phase === "unlinked" || phase === "pending")
      return <StoreLogin onLink={() => router.push("/link")} />;
    return <StoreShield />;
  }
  if (phase === "linked")
    return <Cover key="linked" mode="linked" onPin={unlock} />;
  if (phase === "unlinked" || phase === "pending") {
    return (
      <Cover
        key="unlinked"
        mode="unlinked"
        onLink={() => router.push("/link")}
      />
    );
  }
  return <Cover key="shield" mode="shield" />;
}
