import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { AppShell } from "./components/AppShell";
import { useApp } from "./context/AppContext";
import { AuthPage } from "./pages/AuthPage";
import { ChatPage } from "./pages/ChatPage";
import { DocumentsPage } from "./pages/DocumentsPage";
import { EvaluationPage } from "./pages/EvaluationPage";
import { RetrievalPage } from "./pages/RetrievalPage";
import { SettingsPage } from "./pages/SettingsPage";
import { getToken } from "./api/client";

function Guard({ children }: { children: React.ReactNode }) {
  const { user, loading } = useApp();
  const location = useLocation();
  if (loading) return <div className="boot"><div className="spinner"/><span>Loading workspace…</span></div>;
  if (!getToken() || !user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <>{children}</>;
}

export default function App() {
  return <Routes>
    <Route path="/login" element={<AuthPage/>} />
    <Route element={<Guard><AppShell/></Guard>}>
      <Route path="/" element={<ChatPage/>} />
      <Route path="/documents" element={<DocumentsPage/>} />
      <Route path="/evaluation" element={<EvaluationPage/>} />
      <Route path="/retrieval" element={<RetrievalPage/>} />
      <Route path="/settings" element={<SettingsPage/>} />
    </Route>
    <Route path="*" element={<Navigate to="/" replace/>}/>
  </Routes>;
}
