import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { useFetch } from "@/hooks/useList";

// CX REQ-1091/1092: SitePe's page may sit in a frame only on these addresses; anywhere else it opens in a new tab
export const FRAME_HOSTS = ["billpe.com", "www.billpe.com"];
export const frameHere = () => FRAME_HOSTS.includes(window.location.hostname);

/** Who may press Site Reports (home company only; everyone else never asks). */
export function useSiteReports() {
  const { user } = useAuth();
  const { data } = useFetch(user?.platform_company ? "/site-reports/me" : null);
  return {
    allowed: !!data?.allowed,
    mode: data?.mode || "none",
    ready: !user?.platform_company || !!data,
  };
}

/** A fresh one-time link on every call (REQ-1093). Never stored. */
export const freshLink = () => api.post("/site-reports/open").then((r) => r.data.site_reports_url);

/** New-tab mode: the tab opens inside the click (no pop-up block), then goes to SitePe once the link is back. */
export function openInNewTab() {
  const tab = window.open("", "_blank");
  if (tab) {
    tab.opener = null;
    tab.document.title = "Site Reports";
  }
  return freshLink()
    .then((url) => {
      if (tab) tab.location.replace(url);
      else window.location.assign(url);
    })
    .catch((e) => {
      if (tab) tab.close();
      toast.error(errMsg(e, "SitePe is not answering. Please try again later."), {
        id: "site-reports-error",
      });
    });
}

/** The menu item and the Reports card: frame page on billpe.com, a new tab anywhere else. */
export function pressSiteReports(e) {
  if (frameHere()) return;
  e.preventDefault();
  openInNewTab();
}
