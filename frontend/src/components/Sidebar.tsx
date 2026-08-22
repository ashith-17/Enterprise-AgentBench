import { NavLink } from "react-router-dom";
import { BarChart3, Files, Search, MessageSquare, Settings, LogOut, Plus } from "lucide-react";
import { useApp } from "../context/AppContext";

const items = [
  { to: "/", label: "Chat", icon: MessageSquare },
  { to: "/documents", label: "Documents", icon: Files },
  { to: "/evaluation", label: "Evaluation", icon: BarChart3 },
  { to: "/retrieval", label: "Retrieval Inspector", icon: Search },
  { to: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
  const { user, organizations, projects, agents, currentOrganization, currentProject, currentAgent, setCurrentOrganization, setCurrentProject, setCurrentAgent, createAgent, signOut } = useApp();
  const orgProjects = projects.filter((p) => p.organization_id === currentOrganization?.id);

  return (
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark">EA</div><div><strong>Enterprise-AgentBench</strong><span>Knowledge workspace</span></div></div>

      <div className="workspace-selectors">
        <label>Organization</label>
        <select value={currentOrganization?.id ?? ""} onChange={(e) => setCurrentOrganization(organizations.find(x => x.id === Number(e.target.value)) ?? null)}>
          <option value="">Select organization</option>
          {organizations.map((o) => <option key={o.id} value={o.id}>{o.name}</option>)}
        </select>
        <label>Project</label>
        <select value={currentProject?.id ?? ""} onChange={(e) => setCurrentProject(projects.find(x => x.id === Number(e.target.value)) ?? null)}>
          <option value="">Select project</option>
          {(currentOrganization ? orgProjects : projects).map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
        </select>
        <label>Agent</label>
        {agents.length ? (
          <select value={currentAgent?.id ?? ""} onChange={(e) => setCurrentAgent(agents.find(x => x.id === Number(e.target.value)) ?? null)}>
            <option value="">Select agent</option>
            {agents.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
          </select>
        ) : (
          <button className="create-agent-button" disabled={!currentProject} onClick={() => void createAgent()}>
            <Plus size={14}/> Create default assistant
          </button>
        )}
      </div>

      <nav className="nav">
        {items.map(({ to, label, icon: Icon }) => (
          <NavLink key={to} to={to} className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}>
            <Icon size={17} /> <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="user-chip"><div className="avatar">{(user?.full_name || "U").slice(0,1).toUpperCase()}</div><div><strong>{user?.full_name || "User"}</strong><span>{user?.email || "Signed out"}</span></div></div>
        <button className="ghost-button" onClick={signOut}><LogOut size={16}/> Sign out</button>
      </div>
    </aside>
  );
}
