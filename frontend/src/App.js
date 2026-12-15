import { Suspense, useEffect } from "react";
import { BrowserRouter } from "react-router-dom";
import { Toaster } from "@/components/ui/sonner";
import { toast } from "sonner";
import { lastError } from "@/lib/api";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BASE_PATH } from "@/lib/api";
import { lazyRetry } from "@/lib/lazyRetry";
import { ChunkBoundary } from "@/components/common/ChunkBoundary";
import { Curtain } from "@/components/common/Curtain";
import { useCurtain } from "@/lib/curtain";

// Every error toast carries the correlating request id (matches the backend JSON log line) in its "details".
const _toastError = toast.error.bind(toast);
toast.error = (msg, opts = {}) => {
  const fresh = lastError.request_id && Date.now() - lastError.at < 5000;
  return _toastError(
    msg,
    fresh && !opts.description
      ? { ...opts, description: `Request ID ${lastError.request_id}` }
      : opts,
  );
};

const ErpApp = lazyRetry(() => import("@/apps/erp/ErpApp"));
// Home is the landing screen: with a session, fetch its shell + page chunks in parallel with the session restore so
// nothing waits for them after sign-in. On /login, Login warms them once the form is up (5S S3b: login ≤ 200 KB gz).
if (["/", "/dashboard"].includes(window.location.pathname)) {
  import("@/apps/erp/ErpApp");
  import("@/components/layout/AppShell");
  import("@/pages/v2/Home");
}
const PortalRedirect = lazyRetry(() => import("@/apps/erp/PortalRedirect"));
// STP (REQ-1479…1481): /privacy and /account-deletion are plain public pages: no session, no API call, no router,
// shown even under the Emergency Lock curtain (they carry no company data).
const STORE = window.location.pathname
  .slice((BASE_PATH || "").length)
  .match(/^\/(privacy|account-deletion)\/?$/)?.[1];
const StorePage = lazyRetry(() => import("@/pages/public/StorePages"));

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, refetchOnWindowFocus: false, staleTime: 30000, gcTime: 300000 },
  },
});
// /portal* on the ERP origin redirects to the Expo customer portal (Site Settings → portal_url).
const isPortal = /^\/portal(\/|$)/.test(window.location.pathname);
// Phase C: the ERP lives at the root. Old /erp bookmarks redirect permanently to the same path without the prefix.
if (!BASE_PATH && /^\/erp(\/|$)/.test(window.location.pathname)) {
  const { pathname, search, hash } = window.location;
  window.location.replace(`${pathname.replace(/^\/erp/, "") || "/"}${search}${hash}`);
}

export default function App() {
  const locked = useCurtain();
  useEffect(() => {
    if (locked) queryClient.clear(); // EL2: nothing of the company stays in memory under the curtain
  }, [locked]);
  if (STORE)
    return (
      <Suspense fallback={<div className="min-h-screen bg-white" />}>
        <StorePage page={STORE} />
      </Suspense>
    );
  if (locked) return <Curtain />; // above the router: no route, menu or toast renders
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter basename={isPortal ? "/" : BASE_PATH || "/"}>
        <ChunkBoundary>
          <Suspense fallback={<div className="min-h-screen bg-warm-50" />}>
            {isPortal ? <PortalRedirect /> : <ErpApp />}
          </Suspense>
        </ChunkBoundary>
        <Toaster
          position="bottom-right"
          richColors
          closeButton
          toastOptions={{ duration: 6000 }}
          containerAriaLabel="Notifications"
        />
      </BrowserRouter>
    </QueryClientProvider>
  );
}
