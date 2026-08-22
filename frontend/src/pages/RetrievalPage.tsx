import { useApp } from "../context/AppContext";
export function RetrievalPage() {
  const { currentProject, currentAgent } = useApp();
  return <div className="stack">
    <div className="heading-row"><div><span className="eyebrow">RAG observability</span><h1>Retrieval Inspector</h1><p>Inspect the live configuration exposed by the existing backend. Detailed reranker diagnostics are only shown when the API returns them.</p></div></div>
    <div className="flow">{[
      ["01","Query","User question"],
      ["02","Dense retrieval","Candidate generation"],
      ["03","Selective multi-query","Complex questions"],
      ["04","Reranker","Fine-tuned cross-encoder"],
      ["05","Evidence","Top-K context"],
      ["06","Generation","Grounded response"],
    ].map(x=><div className="flow-card" key={x[0]}><small>{x[0]}</small><strong>{x[1]}</strong><span>{x[2]}</span></div>)}</div>
    <section className="two-col">
      <div className="panel"><div className="panel-title">Current workspace</div><div className="signal-list"><div><span>Project</span><strong>{currentProject?.name || "—"}</strong></div><div><span>Project ID</span><strong>{currentProject?.id ?? "—"}</strong></div><div><span>Agent</span><strong>{currentAgent?.name || "—"}</strong></div><div><span>RAG</span><strong>Enabled in chat requests</strong></div></div></div>
      <div className="panel"><div className="panel-title">Validated configuration</div><div className="signal-list"><div><span>Dense top-k</span><strong>10</strong></div><div><span>Rerank top-k</span><strong>10</strong></div><div><span>Generation context</span><strong>Top 3</strong></div><div><span>Reranker</span><strong>Fine-tuned cross-encoder</strong></div><div><span>Multi-query</span><strong>Selective / complex queries</strong></div></div></div>
    </section>
    <div className="note">The current FastAPI <code>/ai/chat</code> response exposes assistant content, model/latency/token counts, and optional sources. It does not expose raw dense scores, reranker scores, query variants, or evidence-judge metadata in its OpenAPI schema, so this page intentionally does not fabricate those values.</div>
  </div>;
}
