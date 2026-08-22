import { useEffect, useRef, useState } from "react";
import { Download, FileText, RefreshCw, Trash2, UploadCloud } from "lucide-react";
import * as api from "../api/data";
import { useApp } from "../context/AppContext";
import type { Document } from "../types/api";

export function DocumentsPage() {
  const { currentProject } = useApp();
  const [docs, setDocs] = useState<Document[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  async function load() {
    if (!currentProject) return;
    try { setError(""); setDocs(await api.listDocuments(currentProject.id)); } catch (e:any) { setError(e.message); }
  }
  useEffect(() => { void load(); }, [currentProject?.id]);

  async function upload(file?: File) {
    if (!file || !currentProject) return;
    setBusy(true); setError("");
    try { await api.uploadDocument(currentProject.id, file); await load(); }
    catch (e:any) { setError(e.message); }
    finally { setBusy(false); }
  }

  async function remove(id: number) {
    try { await api.deleteDocument(id); await load(); } catch (e:any) { setError(e.message); }
  }

  return <div className="stack">
    <div className="heading-row"><div><span className="eyebrow">Knowledge base</span><h1>Documents</h1><p>Manage documents belonging to the selected project.</p></div><div className="row"><button className="secondary-button" onClick={()=>void load()}><RefreshCw size={15}/> Refresh</button><button className="primary-button" onClick={()=>inputRef.current?.click()} disabled={!currentProject || busy}><UploadCloud size={15}/> Upload</button><input ref={inputRef} hidden type="file" accept=".pdf,.doc,.docx,.txt" onChange={e=>void upload(e.target.files?.[0])}/></div></div>
    {error && <div className="error-banner">{error}</div>}
    <section className="panel">
      <div className="table-wrap"><table><thead><tr><th>Document</th><th>Status</th><th>Type</th><th>Size</th><th>Created</th><th></th></tr></thead>
      <tbody>{docs.map(d=><tr key={d.id}><td><div className="file-cell"><FileText size={16}/><div><strong>{d.filename}</strong><span>ID {d.id}</span></div></div></td><td><span className={`badge ${d.status}`}>{d.status}</span></td><td>{d.file_type}</td><td>{formatBytes(d.file_size)}</td><td>{new Date(d.created_at).toLocaleString()}</td><td><div className="row end"><a className="icon-button" href={`${api.downloadDocument(d.id)}`} title="Download" target="_blank"><Download size={15}/></a><button className="icon-button danger" onClick={()=>void remove(d.id)} title="Delete"><Trash2 size={15}/></button></div></td></tr>)}{!docs.length && <tr><td colSpan={6}><div className="empty-row">No documents in this project yet.</div></td></tr>}</tbody></table></div>
    </section>
  </div>;
}

function formatBytes(bytes: number) {
  if (!bytes) return "—";
  const units = ["B","KB","MB","GB"]; let i=0, n=bytes;
  while(n >= 1024 && i < units.length-1){n/=1024;i++;}
  return `${n.toFixed(i?1:0)} ${units[i]}`;
}
