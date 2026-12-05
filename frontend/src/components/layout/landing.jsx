import { Navigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";

// B3-r1: the sidebar's top-level order (AppShell NAV + Records extras); the first one the role can open is "home"
const ORDER = [
  ["/dashboard", "masters.project.view"],
  ["/projects", "masters.project.view"],
  ["/customers", "sales.customer.view"],
  ["/bookings", "sales.booking.view"],
  ["/payments", "finance.payment.view"],
  ["/construction", "construction.update.view"],
  ["/documents", "documents.document.view"],
  ["/family", "finance.family.view"],
  ["/project-loans", "finance.project_loan.view"],
  ["/reports", "reports.*|masters.flat.view"],
  ["/masters", "masters.*"],
  ["/settings", "admin.settings.view"],
];

export function landingPath(can) {
  return (ORDER.find(([, perm]) => can(perm)) || ["/dashboard"])[0];
}

export function Landing() {
  const { can } = useAuth();
  return <Navigate to={landingPath(can)} replace />;
}
