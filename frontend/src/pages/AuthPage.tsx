import { FormEvent, useState } from "react";
import { login, register } from "../api/auth";
import { useNavigate } from "react-router-dom";

export function AuthPage() {
  const [mode, setMode] = useState<"login"|"register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const nav = useNavigate();

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      if (mode === "register") {
        await register({ email, password, full_name: fullName, phone_number: phone || undefined });
        await login(email, password);
      } else {
        await login(email, password);
      }
      nav("/");
      window.location.reload();
    } catch (err: any) {
      setError(err.message || "Authentication failed");
    } finally { setBusy(false); }
  }

  return <div className="auth-page">
    <div className="auth-card">
      <div className="brand large"><div className="brand-mark">EA</div><div><strong>Enterprise-AgentBench</strong><span>Enterprise AI workspace</span></div></div>
      <div className="auth-copy"><h1>{mode === "login" ? "Welcome back" : "Create your workspace account"}</h1><p>{mode === "login" ? "Sign in to your enterprise knowledge workspace." : "Create an account for the existing FastAPI backend."}</p></div>
      <form onSubmit={submit}>
        {mode === "register" && <><label>Full name<input value={fullName} onChange={e=>setFullName(e.target.value)} required minLength={2}/></label><label>Phone number<input value={phone} onChange={e=>setPhone(e.target.value)}/></label></>}
        <label>Email<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required/></label>
        <label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required minLength={8}/></label>
        {error && <div className="error-banner">{error}</div>}
        <button className="primary-button full" disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}</button>
      </form>
      <button className="link-button" onClick={()=>setMode(mode === "login" ? "register" : "login")}>
        {mode === "login" ? "Need an account? Create one" : "Already have an account? Sign in"}
      </button>
    </div>
  </div>;
}
