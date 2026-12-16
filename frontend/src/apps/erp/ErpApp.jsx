import { Suspense, useEffect, useState } from "react";
import api from "@/lib/api";
import { UNIVERSAL_READY } from "@/lib/flags";
import { Navigate, Route, Routes, useLocation, useParams } from "react-router-dom";
import { AuthProvider, useAuth } from "@/context/AuthContext";
import AppShellLoading, { PageSkeleton } from "@/components/layout/AppShellLoading";
import { Landing } from "@/components/layout/landing";
import Login from "@/pages/Login";
import { EmptyState } from "@/components/common/Bits";
import { ShieldAlert } from "lucide-react";
import { lazyRetry } from "@/lib/lazyRetry";

const AppShell = lazyRetry(() => import("@/components/layout/AppShell"));
const PrintDocument = lazyRetry(() => import("@/pages/PrintDocument"));

const Dashboard = lazyRetry(() => import("@/pages/v2/Home"));
const Projects = lazyRetry(() => import("@/pages/v2/Projects"));
const BuildingView = lazyRetry(() => import("@/pages/BuildingView"));
const ProjectDetail = lazyRetry(() => import("@/pages/v2/ProjectWorkspace"));
const Catalogues = lazyRetry(() => import("@/pages/v2/Catalogues"));
const DocumentsPage = lazyRetry(() => import("@/pages/v2/Documents"));
const FamilyPage = lazyRetry(() => import("@/pages/Family"));
const ProjectLoansPage = lazyRetry(() => import("@/pages/ProjectLoans"));
const DemandsPage = lazyRetry(() => import("@/pages/v2/Demands"));
const AgreementDeskPage = lazyRetry(() => import("@/pages/v2/AgreementDesk"));
const MessagingPage = lazyRetry(() => import("@/pages/v2/Messaging"));
const TemplatesMaster = lazyRetry(() => import("@/pages/masters/Templates"));
const Flats = lazyRetry(() => import("@/pages/Flats"));
const MasterPage = lazyRetry(() => import("@/pages/master/MasterPage"));
const MastersHub = lazyRetry(() => import("@/pages/masters/MastersHub"));
const FlatCost = lazyRetry(() => import("@/pages/masters/FlatCost"));
const FloorTemplates = lazyRetry(() => import("@/pages/masters/FloorTemplates"));
const TowerTemplates = lazyRetry(() => import("@/pages/masters/TowerTemplates"));
const StagePlanTemplates = lazyRetry(() => import("@/pages/masters/StagePlanTemplates"));
const PaymentPlanTemplates = lazyRetry(() => import("@/pages/masters/PaymentPlanTemplates"));
const TowerStagePlans = lazyRetry(() => import("@/pages/masters/TowerStagePlans"));
const TowerPaymentPlans = lazyRetry(() => import("@/pages/masters/TowerPaymentPlans"));
const AdminAdvanced = lazyRetry(() => import("@/pages/admin/AdminAdvanced"));
const CompanyMaster = lazyRetry(() => import("@/pages/masters/Company"));
const ConstructionUpdate = lazyRetry(() => import("@/pages/ConstructionUpdate"));
const Users = lazyRetry(() => import("@/pages/Users"));
const Roles = lazyRetry(() => import("@/pages/Roles"));
const AuditLog = lazyRetry(() => import("@/pages/AuditLog"));
const GlobalHistory = lazyRetry(() => import("@/pages/GlobalHistory"));
const AccessControl = lazyRetry(() => import("@/pages/AccessControl"));
const Settings = lazyRetry(() => import("@/pages/Settings"));
const Definitions = lazyRetry(() => import("@/pages/Definitions"));
const SiteSettingsPage = lazyRetry(() => import("@/pages/cms/SiteSettings"));
const CmsCollection = lazyRetry(() => import("@/pages/cms/CmsCollection"));
const Notices = lazyRetry(() => import("@/pages/cms/Notices"));
const Reports = lazyRetry(() => import("@/pages/Reports"));
const SiteReports = lazyRetry(() => import("@/pages/SiteReports"));
const ReportsHubV3 = lazyRetry(() => import("@/pages/ReportsV3"));
const ReportV3 = lazyRetry(() => import("@/pages/ReportV3"));
const Universal = lazyRetry(() => import("@/pages/Universal"));
const PowerfulReports = lazyRetry(() => import("@/pages/powerful/PowerfulReports"));
const Exports = lazyRetry(() => import("@/pages/Exports"));
const Customers = lazyRetry(() => import("@/pages/v2/Customers"));
const CustomerDetail = lazyRetry(() => import("@/pages/v2/Customer360"));
const CustomerForm = lazyRetry(() => import("@/pages/v2/CustomerForm"));
const Leads = lazyRetry(() => import("@/pages/v2/Leads"));
const Bookings = lazyRetry(() => import("@/pages/v2/Bookings"));
const BookingWizard = lazyRetry(() => import("@/pages/BookingWizard"));
const BookingDetail = lazyRetry(() => import("@/pages/BookingDetail"));
const Payments = lazyRetry(() => import("@/pages/v2/Payments"));
const Roznamcha = lazyRetry(() => import("@/pages/Roznamcha"));
const ServiceRequests = lazyRetry(() => import("@/pages/ServiceRequests"));
const Signup = lazyRetry(() => import("@/pages/Signup"));
const OwnerReset = lazyRetry(() => import("@/pages/OwnerReset"));
const Platform = lazyRetry(() => import("@/pages/Platform"));

function Protected() {
  const { user, loading } = useAuth();
  const loc = useLocation();
  if (loading) return <AppShellLoading />;
  if (!user) return <Navigate to="/login" replace state={{ from: loc.pathname }} />;
  return (
    <Suspense fallback={<AppShellLoading />}>
      <AppShell />
    </Suspense>
  );
}

function Guard({ perm, children }) {
  const { can } = useAuth();
  if (!can(perm))
    return (
      <EmptyState
        icon={ShieldAlert}
        title="Access restricted"
        description="Your role does not include this page. Ask an admin if you need it."
        testId="forbidden-page"
      />
    );
  return children;
}

function PublicOnly({ children }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  return user ? <Navigate to="/" replace /> : children;
}

function PrintGuard({ children }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  return <Suspense fallback={<AppShellLoading />}>{children}</Suspense>;
}

const R = [
  ["website/settings", "website.cms.edit", SiteSettingsPage],
  ["website/notices", "website.cms.view", Notices],
  ["website/:coll", "website.cms.view", CmsCollection],
  ["dashboard", "masters.project.view", Dashboard],
  ["projects", "masters.project.view", Projects],
  ["projects/:id", "masters.project.view", ProjectDetail],
  ["settings/catalogues", "masters.catalogue.view", Catalogues],
  ["flats", "masters.project.view", Flats],
  ["users", "admin.user.view", Users],
  ["admin/access-control", "admin.access_control.manage", AccessControl],
  ["admin/audit-logs", "admin.audit.view", AuditLog],
  ["roles", "admin.role.view", Roles],
  ["audit", "admin.audit.view|admin.history.view", AuditLog], // B2-r1: history holders reach the REQ-930 redirect
  ["history", "admin.history.view", GlobalHistory],
  ["settings", "admin.settings.view", Settings],
  ["settings/definitions", "masters.project.view", Definitions],
  ["customers", "sales.customer.view", Customers],
  ["customers/new", "sales.customer.create", CustomerForm],
  ["customers/:id/edit", "sales.customer.edit", CustomerForm],
  ["customers/:id", "sales.customer.view", CustomerDetail],
  ["leads", "sales.lead.view", Leads],
  ["bookings", "sales.booking.view", Bookings],
  ["bookings/new", "sales.booking.create", BookingWizard],
  ["bookings/:id", "sales.booking.view", BookingDetail],
  ["payments", "finance.payment.view", Payments],
  ["documents", "documents.document.view", DocumentsPage],
  ["family", "finance.family.view", FamilyPage],
  ["project-loans", "finance.project_loan.view", ProjectLoansPage],
  ["demands", "demands.register.view", DemandsPage],
  ["agreement-desk", "sales.agreement.view", AgreementDeskPage],
  ["messaging", "messaging.message.view", MessagingPage],
  ["roznamcha", "finance.roznamcha.view", Roznamcha],
  ["reports/exports", "reports.*", Exports],
  ["reports/powerful/:code", "reports.*", PowerfulReports], // B1b: per-report codes; the API gates each report
  ["reports/powerful", "reports.*", PowerfulReports],
  ["inventory/building", "masters.flat.view", BuildingView],
  ["reports", "reports.*|masters.flat.view", ReportsHubV3],
  ...(UNIVERSAL_READY ? [["reports/universal", "reports.*", Universal]] : []),
  ["reports/v3/:key", "reports.*|masters.flat.view", ReportV3],
  ["reports/:key", "reports.*", Reports],
  ["service-requests", "service.ticket.view", ServiceRequests],
  ["service-requests/:id", "service.ticket.view", ServiceRequests],
];

function BlockRedirect() {
  const { id } = useParams();
  const [to, setTo] = useState(null);
  useEffect(() => {
    api
      .get(`/blocks/${id}`)
      .then((r) => setTo(`/projects/${r.data.project_id}?tab=structure&tower=${id}`))
      .catch(() => setTo("/projects"));
  }, [id]);
  return to ? <Navigate to={to} replace /> : null;
}
function ProjectTabRedirect({ tab }) {
  const { id } = useParams();
  return <Navigate to={`/projects/${id}?tab=${tab}`} replace />;
}
function MasterKindRedirect() {
  const { kind } = useParams();
  return <Navigate to={`/masters/m/${kind}`} replace />;
}

export default function ErpApp() {
  return (
    <AuthProvider>
      <Routes>
        <Route
          path="/login"
          element={
            <PublicOnly>
              <Login />
            </PublicOnly>
          }
        />
        <Route
          path="/signup"
          element={
            <PublicOnly>
              <Suspense fallback={null}>
                <Signup />
              </Suspense>
            </PublicOnly>
          }
        />
        <Route
          path="/owner-reset"
          element={
            <Suspense fallback={null}>
              <OwnerReset />
            </Suspense>
          }
        />
        <Route element={<Protected />}>
          <Route path="/" element={<Landing />} />
          <Route path="/platform" element={<Platform />} />
          <Route path="/master" element={<Navigate to="/masters" replace />} />
          <Route path="/master/:kind" element={<MasterKindRedirect />} />
          <Route path="/projects/new" element={<Navigate to="/projects?new=1" replace />} />
          <Route path="/projects/:id/setup" element={<ProjectTabRedirect tab="structure" />} />
          <Route path="/projects/:id/structure" element={<ProjectTabRedirect tab="structure" />} />
          <Route path="/blocks/:id" element={<BlockRedirect />} />
          <Route
            path="/admin/advanced"
            element={
              <Guard perm="admin.settings.view">
                <AdminAdvanced />
              </Guard>
            }
          />
          <Route
            path="/construction"
            element={
              <Guard perm="construction.update.view">
                <ConstructionUpdate />
              </Guard>
            }
          />
          <Route
            path="/masters"
            element={
              <Guard perm="masters.*">
                <MastersHub />
              </Guard>
            }
          >
            <Route path="m/:kind" element={<MasterPage />} />
            <Route
              path="flat-cost"
              element={
                <Guard perm="masters.flat.view">
                  <FlatCost />
                </Guard>
              }
            />
            <Route
              path="floor-templates"
              element={
                <Guard perm="masters.floor_plan.view">
                  <FloorTemplates />
                </Guard>
              }
            />
            <Route
              path="tower-templates"
              element={
                <Guard perm="masters.project.view">
                  <TowerTemplates />
                </Guard>
              }
            />
            <Route
              path="stage-plan-templates"
              element={
                <Guard perm="masters.stage_plan.view">
                  <StagePlanTemplates />
                </Guard>
              }
            />
            <Route
              path="payment-plan-templates"
              element={
                <Guard perm="masters.payment_plan.view">
                  <PaymentPlanTemplates />
                </Guard>
              }
            />
            <Route
              path="stage-plans"
              element={
                <Guard perm="masters.stage_plan.view">
                  <TowerStagePlans />
                </Guard>
              }
            />
            <Route
              path="m/floor-plan-templates"
              element={<Navigate to="/masters/floor-templates" replace />}
            />
            <Route path="towers" element={<Navigate to="/masters" replace />} />
            <Route path="flats" element={<Navigate to="/flats" replace />} />
            <Route path="projects" element={<Navigate to="/projects" replace />} />
            <Route
              path="company"
              element={
                <Guard perm="masters.company.view">
                  <CompanyMaster />
                </Guard>
              }
            />
            <Route
              path="templates"
              element={
                <Guard perm="masters.template.view">
                  <TemplatesMaster />
                </Guard>
              }
            />
            <Route
              path="payment-plans"
              element={
                <Guard perm="masters.payment_plan.view">
                  <TowerPaymentPlans />
                </Guard>
              }
            />
            <Route path="rate-cards" element={<Navigate to="/projects" replace />} />
          </Route>
          <Route path="/site-visits" element={<Navigate to="/leads?tab=visits" replace />} />
          <Route
            path="/roznamcha"
            element={
              <Guard perm="finance.payment.view">
                <Suspense fallback={<PageSkeleton />}>
                  <Roznamcha />
                </Suspense>
              </Guard>
            }
          />
          <Route
            path="/site-reports"
            element={
              <Suspense fallback={<PageSkeleton />}>
                <SiteReports />
              </Suspense>
            }
          />
          {R.map(([p, perm, C]) => (
            <Route
              key={p}
              path={`/${p}`}
              element={
                <Guard perm={perm}>
                  <C />
                </Guard>
              }
            />
          ))}
        </Route>
        <Route
          path="/print/receipt/:id"
          element={
            <PrintGuard>
              <PrintDocument kind="receipt" />
            </PrintGuard>
          }
        />
        <Route
          path="/print/demand/:bookingId/:demandId"
          element={
            <PrintGuard>
              <PrintDocument kind="demand" />
            </PrintGuard>
          }
        />
        <Route
          path="/print/statement/:bookingId"
          element={
            <PrintGuard>
              <PrintDocument kind="statement" />
            </PrintGuard>
          }
        />
        <Route
          path="/print/allotment/:bookingId"
          element={
            <PrintGuard>
              <PrintDocument kind="allotment" />
            </PrintGuard>
          }
        />
        <Route
          path="/print/cost-sheet/:bookingId"
          element={
            <PrintGuard>
              <PrintDocument kind="cost_sheet" />
            </PrintGuard>
          }
        />
        <Route path="/*" element={<Protected />}>
          <Route path="*" element={<Landing />} />
        </Route>
      </Routes>
    </AuthProvider>
  );
}
