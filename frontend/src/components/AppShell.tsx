import { Outlet, Link } from "react-router-dom";
import { Moon, Sun, Wifi, WifiOff } from "lucide-react";
import { Sidebar } from "./Sidebar";
import { useApp } from "../context/AppContext";
import { useEffect, useState } from "react";

export function AppShell() {
  const { connected, currentProject, user } = useApp();
  const [dark, setDark] = useState(() => localStorage.getItem("eab_theme") === "dark");

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("eab_theme", dark ? "dark" : "light");
  }, [dark]);

  return <div className="app-shell">
    <Sidebar />
    <main className="main">
      <header className="topbar">
        <div><div className="eyebrow">Enterprise AI workspace</div><div className="top-title">{currentProject?.name || "Select a project"}</div></div>
        <div className="top-actions">
          <span className={`status ${connected ? "online" : "offline"}`}>{connected ? <Wifi size={14}/> : <WifiOff size={14}/>} {connected ? "API online" : "API offline"}</span>
          <span className="top-user">{user?.full_name || ""}</span>
          <button className="icon-button" onClick={() => setDark(v => !v)} aria-label="Toggle theme">{dark ? <Sun size={18}/> : <Moon size={18}/>}</button>
        </div>
      </header>
      <div className="content"><Outlet /></div>
    </main>
  </div>;
}

export function RequireProject({ children }: { children: React.ReactNode }) {
  const { currentProject, currentAgent } = useApp();
  if (!currentProject || !currentAgent) {
    return <div className="empty-page"><div className="empty-icon">◇</div><h2>Select a project and agent</h2><p>Choose an organization, project, and agent from the sidebar before using the workspace.</p><Link className="primary-button" to="/settings">Open settings</Link></div>;
  }
  return <>{children}</>;
}
