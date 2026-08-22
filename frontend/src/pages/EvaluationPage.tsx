const metrics = [
  ["Recall@5", "78.33%", "retrieval"],
  ["Precision@5", "20.67%", "retrieval"],
  ["MRR", "71.09%", "retrieval"],
  ["NDCG@5", "71.64%", "retrieval"],
  ["Answerability accuracy", "96.67%", "answerability"],
  ["False accepts", "0", "answerability"],
  ["False rejects", "1", "answerability"],
  ["Relevance", "94.62%", "generation"],
  ["Faithfulness", "90.38%", "generation"],
  ["Groundedness", "90.38%", "generation"],
];

const categories = [
  ["Direct", "90%", "83.5%", "84.31%"],
  ["Paraphrase", "100%", "80%", "85.1%"],
  ["Hard negative", "80%", "66.67%", "70%"],
  ["Multi-chunk", "75%", "78.57%", "75%"],
  ["Unanswerable", "0%", "0%", "0%"],
  ["Cross-document", "83.33%", "83.33%", "76.89%"],
];

export function EvaluationPage() {
  return <div className="stack">
    <div className="heading-row"><div><span className="eyebrow">Validated benchmark snapshot</span><h1>Evaluation</h1><p>Static results from the validated 30-sample benchmark. These values are not live API measurements.</p></div><span className="badge success">30 samples</span></div>
    <section className="metric-grid">{metrics.map(([name,value,type])=><div className="metric-card" key={name}><span>{name}</span><strong>{value}</strong><small>{type}</small></div>)}</section>
    <section className="two-col">
      <div className="panel"><div className="panel-title">System behavior</div><div className="signal-list"><div><span>Selective multi-query</span><strong>8 / 30</strong></div><div><span>Evidence judge</span><strong>15 / 30</strong></div><div><span>Correct abstentions</span><strong>3 / 3</strong></div><div><span>False accepts</span><strong>0</strong></div></div></div>
      <div className="panel"><div className="panel-title">Generation quality</div><div className="bars">{[["Relevance",94.62],["Faithfulness",90.38],["Groundedness",90.38]].map(([k,v])=><div className="bar-row" key={String(k)}><div><span>{k}</span><b>{v}%</b></div><div className="bar"><i style={{width:`${v}%`}} /></div></div>)}</div></div>
    </section>
    <section className="panel"><div className="panel-title">Category results</div><div className="table-wrap"><table><thead><tr><th>Category</th><th>Recall@5</th><th>MRR</th><th>NDCG@5</th></tr></thead><tbody>{categories.map(r=><tr key={r[0]}>{r.map((c,i)=><td key={i}>{c}</td>)}</tr>)}</tbody></table></div></section>
  </div>;
}
