import { useState } from "react";
import { apiBaseUrl, setApiBaseUrl } from "../api/client";
import { useApp } from "../context/AppContext";
import * as dataApi from "../api/data";

export function SettingsPage() {
  const { organizations, projects, currentOrganization, currentProject, refreshAll } = useApp();
  const [orgName, setOrgName] = useState("");
  const [projectName, setProjectName] = useState("");
  const [apiBase, setApiBase] = useState(apiBaseUrl());
  const [status, setStatus] = useState("");

  async function createOrg() {
    if (!orgName.trim()) return;
    await dataApi.createOrganization({ name: orgName.trim(), slug: orgName.trim().toLowerCase().replace(/[^a-z0-9]+/g,"-") });
    setOrgName(""); setStatus("Organization created."); await refreshAll();
  }
  async function createProject() {
    if (!projectName.trim() || !currentOrganization) return;
    await dataApi.createProject({ organization_id: currentOrganization.id, name: projectName.trim() });
    setProjectName(""); setStatus("Project created."); await refreshAll();
  }

  return <div className="stack">
    <div className="heading-row"><div><span className="eyebrow">Workspace configuration</span><h1>Settings</h1><p>Manage the frontend connection and the resources exposed by your backend.</p></div></div>
    {status && <div className="success-banner">{status}</div>}
    <section className="two-col">
      <div className="panel"><div className="panel-title">API connection</div><div className="settings-field"><label>FastAPI base URL</label><input value={apiBase} onChange={e=>setApiBase(e.target.value)} /><button className="secondary-button" onClick={()=>{setApiBaseUrl(apiBase); setStatus("API base URL saved.");}}>Save</button></div></div>
      <div className="panel"><div className="panel-title">Current selection</div><div className="signal-list"><div><span>Organization</span><strong>{currentOrganization?.name || "—"}</strong></div><div><span>Project</span><strong>{currentProject?.name || "—"}</strong></div><div><span>Organizations</span><strong>{organizations.length}</strong></div><div><span>Projects</span><strong>{projects.length}</strong></div></div></div>
    </section>
    <section className="two-col">
      <div className="panel"><div className="panel-title">Create organization</div><div className="settings-field"><label>Name</label><input value={orgName} onChange={e=>setOrgName(e.target.value)} placeholder="Acme Corporation" /><button className="primary-button" onClick={()=>void createOrg()}>Create</button></div></div>
      <div className="panel"><div className="panel-title">Create project</div><div className="settings-field"><label>Project name</label><input value={projectName} onChange={e=>setProjectName(e.target.value)} placeholder="Knowledge Base" /><button className="primary-button" disabled={!currentOrganization} onClick={()=>void createProject()}>Create</button></div></div>
    </section>
  </div>;
}
