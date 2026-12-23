import { Navigate, Route, Routes } from "react-router-dom";
import { lazy, Suspense, useEffect } from "react";
import { useAuth } from "./auth/AuthProvider";
import ProtectedRoute from "./components/ProtectedRoute";
import AuthPage from "./pages/AuthPage";
import LandingPage from "./pages/LandingPage";
import { roleDashboardPath } from "./lib/api";

const DashboardPage = lazy(() => import("./pages/DashboardPage"));

function DashboardLoading() {
  return <div className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><span className="h-9 w-9 animate-spin rounded-full border-4 border-blue-100 border-t-blue-600" /></div>;
}

function IndexRoute() {
  const { user, loading, authError, refreshUser } = useAuth();
  if (loading) return <div className="min-h-screen bg-slate-50 dark:bg-slate-950" />;
  if (authError) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 p-6 dark:bg-slate-950"><section className="max-w-md rounded-2xl border border-slate-200 bg-white p-7 text-center shadow-soft dark:border-slate-800 dark:bg-slate-900"><h1 className="text-lg font-bold text-slate-900 dark:text-white">Can’t verify your session</h1><p role="alert" className="mt-2 text-sm text-slate-500">{authError}</p><button onClick={() => { void refreshUser().catch(() => undefined); }} className="mt-5 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700">Try again</button></section></main>;
  }
  return user ? <Navigate to={roleDashboardPath[user.role]} replace /> : <LandingPage />;
}

function DashboardHome() {
  const { user, loading } = useAuth();
  if (loading) return <div className="min-h-screen bg-slate-50 dark:bg-slate-950" />;
  return user ? <Navigate to={roleDashboardPath[user.role]} replace /> : <Navigate to="/login" replace />;
}

export default function App() {
  useEffect(() => {
    document.documentElement.classList.toggle("dark", localStorage.getItem("classpulse_theme") === "dark");
  }, []);

  return (
    <Routes>
      <Route path="/" element={<IndexRoute />} />
      <Route path="/login" element={<AuthPage mode="login" />} />
      <Route path="/register" element={<AuthPage mode="register" />} />
      <Route path="/dashboard" element={<DashboardHome />} />
      <Route element={<ProtectedRoute roles={["admin"]} />}><Route path="/admin" element={<Suspense fallback={<DashboardLoading />}><DashboardPage /></Suspense>} /></Route>
      <Route element={<ProtectedRoute roles={["teacher"]} />}><Route path="/teacher" element={<Suspense fallback={<DashboardLoading />}><DashboardPage /></Suspense>} /></Route>
      <Route element={<ProtectedRoute roles={["student"]} />}><Route path="/student" element={<Suspense fallback={<DashboardLoading />}><DashboardPage /></Suspense>} /></Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
