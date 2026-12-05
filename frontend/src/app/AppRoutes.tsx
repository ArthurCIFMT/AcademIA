import { Link, Navigate, Outlet, Route, Routes, useLocation, useMatch, useOutletContext, useParams } from "react-router-dom";

import { Attendance, StaffAttendance } from "../features/attendance/Attendance";
import { Occupancy } from "../features/occupancy/Occupancy";
import { AssessmentPage } from "../features/assessments/AssessmentPage";
import { AssignmentPage, MyAssignmentsPage } from "../features/assignments/AssignmentPages";
import { LoginForm } from "../features/auth/LoginForm";
import { RequestRecoveryPage, ResetPasswordPage } from "../features/auth/RecoveryPages";
import { useSession, type SessionController } from "../features/auth/useSession";
import { AdminClassSchedule, PublicClassSchedule } from "../features/classes/ClassSchedule";
import { AdminBilling, ClientBilling } from "../features/billing/Billing";
import { Checkout } from "../features/checkout/Checkout";
import { FacialRecognition } from "../features/biometrics/FacialRecognition";
import { MembershipsPage, PlansPage } from "../features/memberships/Memberships";
import { EquipmentCatalogPage, EquipmentInventoryPage } from "../features/equipment/EquipmentPages";
import { TrainingQueuePage, TrainingReviewPage } from "../features/training-review/TrainingReview";
import { CorpusPage } from "../features/corpus/CorpusPage";
import { MyTrainingPage } from "../features/my-training/MyTraining";
import { WorkoutEditorPage } from "../features/training-editor/WorkoutEditor";
import { Dashboard } from "../features/dashboard/Dashboard";
import { ExerciseCatalog } from "../features/exercises/ExerciseCatalog";
import { InviteOnboardingPage, OwnOnboardingPage } from "../features/onboarding/OnboardingPages";
import { ManualPayments } from "../features/payment-confirmation/ManualPayments";
import { PendingNotices } from "../features/notifications/PendingNotices";
import { ClientDirectory } from "../features/clients/ClientDirectory";
import { OwnProfile } from "../features/profile/OwnProfile";
import { StaffDirectory } from "../features/staff/StaffDirectory";
import { ServiceStatus } from "../features/status/ServiceStatus";
import { roles, type Role, type Session } from "../lib/api/auth";
import { Button, StatusMessage } from "../ui/primitives";
import { areaHome, areas, clientAttendanceBase, occupancyPath, ownProfilePath, paths } from "./areaNavigation";
import { AssistantPage } from "./AssistantPage";
import { AreaFrame, PublicFrame, PublicLayout } from "./Frames";

function SessionBoundary() {
  const isOnboarding = useMatch(paths.clientOnboarding) !== null;
  const isEquipmentAdmin = useMatch(paths.equipment) !== null;
  const isClassesAdmin = useMatch(paths.adminClasses) !== null;
  const isPlans = useMatch(paths.adminPlans) !== null;
  const isMemberships = useMatch(paths.attendantMemberships) !== null;
  const isFacialRecognition = useMatch(paths.attendantRecognition) !== null;
  const isAdminExercises = useMatch(paths.adminExercises) !== null;
  const isInstructorExercises = useMatch(paths.instructorExercises) !== null;
  const isWorkoutEditor = useMatch("/area/instrutor/clientes/:clientId/treinos") !== null;
  const isTrainingReview = useMatch("/area/instrutor/clientes/:clientId/treinos/:versionId/revisao") !== null;
  const isTechnicalCorpus = useMatch(paths.corpus) !== null;
  const isCorpus = useMatch("/area/administracao/corpus") !== null || isTechnicalCorpus;
  const isAIGeneration = useMatch(paths.clientGeneration) !== null;
  const isChat = useMatch(paths.clientAssistant) !== null;
  const session = useSession(isChat || isAIGeneration || isCorpus || isOnboarding || isEquipmentAdmin || isClassesAdmin || isPlans || isMemberships || isFacialRecognition || isAdminExercises || isInstructorExercises || isWorkoutEditor || isTrainingReview);
  const { state } = session;

  if (state.status === "checking") return <PublicFrame><StatusMessage state="loading" title="Verificando sessão…" /></PublicFrame>;
  if (state.status === "signingOut") return <PublicFrame><StatusMessage state="loading" title="Encerrando sessão…" /></PublicFrame>;
  if (state.status === "unavailable") {
    return (
      <PublicFrame>
        <StatusMessage state="error" title="Não foi possível verificar sua sessão." />
        <Button onClick={() => void session.retrySession()}>Tentar novamente</Button>
      </PublicFrame>
    );
  }
  if (state.status === "logoutFailed") {
    return (
      <PublicFrame>
        <StatusMessage state="error" title="Não foi possível confirmar a saída." />
        <Button onClick={() => void session.signOut()}>Tentar novamente</Button>
      </PublicFrame>
    );
  }
  return <Outlet context={session} />;
}

function LoginPage() {
  const { state, signIn } = useOutletContext<SessionController>();

  if (state.status === "active") return <Navigate to="/area" replace />;
  return (
    <PublicFrame>
      <LoginForm onLogin={signIn} notice={state.status === "expired"
        ? <p role="status">Sua sessão expirou. Entre novamente.</p>
        : state.status === "denied"
          ? <StatusMessage state="error" title="Acesso não permitido. Entre novamente." /> : null} />
    </PublicFrame>
  );
}

function AccessDenied() {
  return (
    <section className="site-denied" role="alert">
      <h1>Acesso não permitido</h1>
      <p>Você precisa de permissão para acessar esta área.</p>
    </section>
  );
}

type Feature = "assistant" | "staff" | "clients" | "assignments" | "my-assignments"
  | "onboarding" | "assessments" | "equipment" | "exercises" | "training-editor" | "training-review"
  | "training-queue" | "my-training" | "corpus" | "admin-classes" | "client-classes" | "admin-plans" | "memberships" | "facial-recognition"
  | "own-attendance" | "staff-attendance" | "occupancy" | "manual-payments" | "admin-billing" | "client-billing" | "client-checkout"
  | "client-equipment" | "own-profile";

function AreaContent({ feature, role, session, retrySession }: {
  feature?: Feature; role: Role; session: Session; retrySession: () => Promise<void>;
}) {
  const { user_id: userId, csrf_token: csrf } = session;
  const { clientId } = useParams();
  const location = useLocation();
  switch (feature) {
    case "equipment": return <EquipmentInventoryPage key={userId} csrf={csrf} />;
    case "client-equipment": return <EquipmentCatalogPage inClientArea />;
    case "own-profile": return <OwnProfile key={userId} csrf={csrf} />;
    case "admin-classes": return <AdminClassSchedule key={userId} csrf={csrf} />;
    case "client-classes": return <PublicClassSchedule inClientArea />;
    case "admin-plans": return <PlansPage key={userId} csrf={csrf} />;
    case "memberships": return <MembershipsPage key={userId} csrf={csrf} />;
    case "facial-recognition": return <FacialRecognition key={userId} csrf={csrf} />;
    case "exercises": return <ExerciseCatalog key={userId} csrf={csrf} />;
    case "onboarding": return <OwnOnboardingPage key={userId} csrf={csrf} />;
    case "staff": return <StaffDirectory key={userId} session={session} onAccessChange={retrySession} />;
    case "assignments": return <AssignmentPage csrf={csrf} />;
    case "training-review": return <TrainingReviewPage key={userId} csrf={csrf} userId={userId} />;
    case "training-queue": return <TrainingQueuePage key={userId} />;
    case "assistant": return <AssistantPage key={userId} csrf={csrf} />;
    case "my-training": return <MyTrainingPage key={userId} clientId={userId} />;
    case "training-editor": return <WorkoutEditorPage key={userId} csrf={csrf} userId={userId} />;
    case "assessments": return <AssessmentPage key={userId} csrf={csrf} />;
    case "my-assignments": return <div className="area-overview" key={userId}><MyAssignmentsPage csrf={csrf} /><PendingNotices /></div>;
    case "admin-billing": return <AdminBilling key={userId} clientsPath={paths.adminClients} csrf={csrf} />;
    case "client-billing": return <ClientBilling key={userId} checkoutPath={paths.clientCheckout} />;
    case "client-checkout": return <Checkout key={userId} csrf={csrf} billingPath={paths.clientBilling} />;
    case "manual-payments": return <ManualPayments key={userId} back={paths.adminClients} csrf={csrf} />;
    case "own-attendance": return <Attendance key={userId} />;
    case "staff-attendance": {
      const query = new URLSearchParams(location.search);
      const back = role === "ADMINISTRADOR" ? paths.adminClients : paths.attendantClients;
      const target = role === "ATENDENTE" && clientId && query.get("origem") === "cliente"
        ? back + "?" + new URLSearchParams({
          cliente: clientId, aba: query.get("aba") === "cadastro" ? "cadastro" : "matricula",
          busca: query.get("busca") ?? "", pagina: query.get("pagina") ?? "1",
        }) : back;
      return <StaffAttendance key={userId} back={target} />;
    }
    case "occupancy": return <Occupancy key={userId} />;
    case "clients": return <ClientDirectory key={userId} session={session} onAccessChange={retrySession}
      attendanceBase={role === "ADMINISTRADOR" || role === "ATENDENTE" ? clientAttendanceBase(role) : undefined}
      paymentsBase={role === "ADMINISTRADOR" ? paths.adminClients : undefined}
      membershipAccess={role === "ATENDENTE"} />;
    case "corpus": return <CorpusPage key={userId} csrf={csrf} />;
    default:
      if (role === "ADMINISTRADOR") return <div className="area-overview" key={userId}>
        <Dashboard />
        <PendingNotices />
      </div>;
      return null;
  }
}

function AreaPage({ requiredRole, feature }: { requiredRole?: Role; feature?: Feature }) {
  const { state, signOut, retrySession } = useOutletContext<SessionController>();
  const { pathname } = useLocation();

  if (state.status === "denied") {
    return (
      <PublicFrame>
        <AccessDenied />
        <Link to="/login">Entrar novamente</Link>
      </PublicFrame>
    );
  }
  if (state.status !== "active") return <Navigate to="/login" replace />;

  const allowed = roles.filter((role) => state.session.roles.includes(role));
  if (!requiredRole && allowed.length > 0) {
    return <Navigate to={areaHome[allowed[0]]} replace />;
  }
  const role = requiredRole && allowed.includes(requiredRole) ? requiredRole : undefined;
  if (role && !feature && areaHome[role] !== areas[role].path) {
    return <Navigate to={areaHome[role]} replace />;
  }
  const maintenance = import.meta.env.VITE_CORPUS_MAINTENANCE_ENABLED === "true";
  const activePath = feature === "assistant" ? paths.clientAssistant
    : feature === "training-review" ? paths.reviews
    : feature === "training-editor" || feature === "assessments" ? paths.assignedClients
      : feature === "manual-payments" || feature === "admin-billing" ? paths.adminClients
      : feature === "staff-attendance" ? (role === "ADMINISTRADOR" ? paths.adminClients : paths.attendantClients)
        : pathname.replace(/\/+$/, "").toLowerCase();
  return (
    <AreaFrame role={role} allowed={allowed} activePath={activePath} maintenance={maintenance} signOut={signOut}>
      {role && (feature !== "corpus" || maintenance)
        ? <AreaContent feature={feature} role={role} session={state.session} retrySession={retrySession} />
        : <AccessDenied />}
    </AreaFrame>
  );
}

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route path="/" element={
          <section className="site-welcome">
            <h1>AcademIA</h1>
            <p>Gestão de academia e acompanhamento de treinos.</p>
            <div className="site-entry-links">
              <Link to="/login">Entrar</Link>
              <Link to={paths.equipmentCatalog}>Equipamentos disponíveis</Link>
              <Link to={paths.publicClasses}>Agenda de aulas</Link>
            </div>
            <ServiceStatus />
          </section>
        } />
        <Route path={paths.equipmentCatalog} element={<EquipmentCatalogPage />} />
        <Route path={paths.publicClasses} element={<PublicClassSchedule />} />
        <Route path="/recuperar-acesso" element={<RequestRecoveryPage />} />
        <Route path="/redefinir-senha" element={<ResetPasswordPage key="redefinir" />} />
        <Route path="/primeiro-acesso" element={<ResetPasswordPage key="primeiro-acesso" firstAccess />} />
        <Route path="/onboarding/convite" element={<div className="site-invitation"><InviteOnboardingPage /></div>} />
      </Route>
      <Route element={<SessionBoundary />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/area" element={<AreaPage />} />
        <Route path={paths.adminExercises} element={<AreaPage requiredRole="ADMINISTRADOR" feature="exercises" />} />
        <Route path={paths.instructorExercises} element={<AreaPage requiredRole="INSTRUTOR" feature="exercises" />} />
        <Route path="/area/administracao/corpus" element={<Navigate to={paths.corpus} replace />} />
        <Route path={paths.corpus} element={<AreaPage requiredRole="ADMINISTRADOR" feature="corpus" />} />
        <Route path={paths.equipment} element={<AreaPage requiredRole="ADMINISTRADOR" feature="equipment" />} />
        <Route path={paths.adminClasses} element={<AreaPage requiredRole="ADMINISTRADOR" feature="admin-classes" />} />
        <Route path={paths.adminPlans} element={<AreaPage requiredRole="ADMINISTRADOR" feature="admin-plans" />} />
        <Route path={paths.attendantRecognition} element={<AreaPage requiredRole="ATENDENTE" feature="facial-recognition" />} />
        <Route path={paths.attendantMemberships} element={<AreaPage requiredRole="ATENDENTE" feature="memberships" />} />
        <Route path={paths.staff} element={<AreaPage requiredRole="ADMINISTRADOR" feature="staff" />} />
        <Route path={paths.adminClients} element={<AreaPage requiredRole="ADMINISTRADOR" feature="clients" />} />
        <Route path={paths.adminClients + "/:clientId/cobrancas"}
          element={<AreaPage requiredRole="ADMINISTRADOR" feature="admin-billing" />} />
        <Route path={paths.adminClients + "/:clientId/pagamentos"}
          element={<AreaPage requiredRole="ADMINISTRADOR" feature="manual-payments" />} />
        <Route path={paths.attendantClients} element={<AreaPage requiredRole="ATENDENTE" feature="clients" />} />
        <Route path={paths.assignments} element={<AreaPage requiredRole="ADMINISTRADOR" feature="assignments" />} />
        <Route path={paths.assignedClients} element={<AreaPage requiredRole="INSTRUTOR" feature="my-assignments" />} />
        <Route path={paths.reviews} element={<AreaPage requiredRole="INSTRUTOR" feature="training-queue" />} />
        <Route path="/area/instrutor/clientes/:clientId/treinos/:versionId/revisao" element={<AreaPage requiredRole="INSTRUTOR" feature="training-review" />} />
        <Route path="/area/instrutor/clientes/:clientId/treinos" element={<AreaPage requiredRole="INSTRUTOR" feature="training-editor" />} />
        <Route path="/area/instrutor/clientes/:clientId/avaliacoes" element={<AreaPage requiredRole="INSTRUTOR" feature="assessments" />} />
        <Route path={paths.clientAssistant} element={<AreaPage requiredRole="CLIENTE" feature="assistant" />} />
        <Route path={paths.clientGeneration} element={<AreaPage requiredRole="CLIENTE" feature="assistant" />} />
        <Route path={paths.clientTraining} element={<AreaPage requiredRole="CLIENTE" feature="my-training" />} />
        <Route path={paths.clientOnboarding} element={<AreaPage requiredRole="CLIENTE" feature="onboarding" />} />
        <Route path={paths.clientClasses} element={<AreaPage requiredRole="CLIENTE" feature="client-classes" />} />
        <Route path={paths.clientEquipment} element={<AreaPage requiredRole="CLIENTE" feature="client-equipment" />} />
        <Route path={paths.clientBilling} element={<AreaPage requiredRole="CLIENTE" feature="client-billing" />} />
        <Route path={paths.clientCheckout} element={<AreaPage requiredRole="CLIENTE" feature="client-checkout" />} />
        <Route path={paths.clientAttendance} element={<AreaPage requiredRole="CLIENTE" feature="own-attendance" />} />
        {(["ATENDENTE", "ADMINISTRADOR"] as const).map(role =>
          <Route key={role} path={clientAttendanceBase(role) + "/:clientId"}
            element={<AreaPage requiredRole={role} feature="staff-attendance" />} />)}
        {roles.map(role => <Route key={role} path={occupancyPath(role)} element={<AreaPage requiredRole={role} feature="occupancy" />} />)}
        {roles.map(role => <Route key={ownProfilePath(role)} path={ownProfilePath(role)} element={<AreaPage requiredRole={role} feature="own-profile" />} />)}
        {roles.map(role => <Route key={role} path={areas[role].path} element={<AreaPage requiredRole={role} />} />)}
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
