import { FormEvent, useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import { Plus, Send, Trash2, Bot, User, Sparkles } from "lucide-react";
import { useApp } from "../context/AppContext";
import { listMessages, deleteConversation } from "../api/data";
import { sendChat } from "../api/chat";
import type { ChatResponse, Message } from "../types/api";

export function ChatPage() {
  const { currentProject, currentAgent, currentConversation, conversations, setCurrentConversation, createConversation } = useApp();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [lastResponse, setLastResponse] = useState<ChatResponse | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!currentConversation) { setMessages([]); return; }
    void listMessages(currentConversation.id).then(setMessages).catch(() => setMessages([]));
  }, [currentConversation]);

  async function ensureConversation() {
    if (currentConversation) return currentConversation;
    return createConversation("New conversation");
  }

  async function submit(e?: FormEvent) {
    e?.preventDefault();
    const text = input.trim();
    if (!text || busy) return;
    const conversation = await ensureConversation();
    if (!conversation) {
      setError(currentProject
        ? "Select or create an agent for this project before starting a conversation."
        : "Select a project before starting a conversation.");
      return;
    }
    setError("");
    const optimistic: Message = { id: Date.now(), conversation_id: conversation.id, role: "user", content: text, model_name: null, prompt_tokens: 0, completion_tokens: 0, total_tokens: 0, latency: null, is_active: true };
    setMessages(prev => [...prev, optimistic]);
    setInput(""); setBusy(true); setLastResponse(null);
    try {
      const response = await sendChat({ conversation_id: conversation.id, message: text, use_rag: true, rag_top_k: 10, rag_rerank_top_k: 10 });
      const assistant: Message = { id: Date.now() + 1, conversation_id: conversation.id, role: "assistant", content: response.content, model_name: response.model, prompt_tokens: response.prompt_tokens, completion_tokens: response.completion_tokens, total_tokens: response.total_tokens, latency: response.latency, is_active: true };
      setMessages(prev => [...prev, assistant]);
      setLastResponse(response);
    } catch (err: any) {
      setError(err.message || "The chat request failed.");
      setLastResponse({ content: `Request failed: ${err.message}`, model: "", prompt_tokens: 0, completion_tokens: 0, total_tokens: 0, latency: 0, sources: [] });
    } finally { setBusy(false); }
  }

  async function newConversation() {
    const c = await createConversation("New conversation");
    if (c) setMessages([]);
  }

  return <div className="chat-layout">
    <section className="conversation-list panel">
      <div className="panel-head"><div><span className="eyebrow">Conversations</span><h2>Workspace chat</h2></div><button className="icon-button" onClick={newConversation}><Plus size={17}/></button></div>
      <div className="conversation-items">
        {conversations.map(c => <button key={c.id} className={`conversation-item ${currentConversation?.id === c.id ? "selected" : ""}`} onClick={()=>setCurrentConversation(c)}><div className="conversation-dot"/><div><strong>{c.title}</strong><span>ID {c.id} · {c.status}</span></div></button>)}
        {!conversations.length && <div className="muted">No conversations yet. Send a message to create one.</div>}
      </div>
    </section>

    <section className="chat-main panel">
      <div className="chat-head"><div><span className="eyebrow">RAG assistant</span><h1>{currentConversation?.title || "New conversation"}</h1><p>{currentProject?.name} · {currentAgent?.name}</p></div>{currentConversation && <button className="ghost-button" onClick={async()=>{await deleteConversation(currentConversation.id); setCurrentConversation(null);}}><Trash2 size={15}/> Delete</button>}</div>
      {error && <div className="error-banner chat-error">{error}</div>}<div className="message-scroller">
        {!messages.length && <div className="chat-empty"><div className="spark"><Sparkles/></div><h2>Ask about your enterprise knowledge</h2><p>Answers are generated through the configured FastAPI agent and RAG pipeline. Evidence is shown when the backend returns source metadata.</p></div>}
        {messages.map(m => <article key={m.id} className={`message ${m.role === "assistant" ? "assistant" : "user"}`}>
          <div className="message-icon">{m.role === "assistant" ? <Bot size={16}/> : <User size={16}/>}</div>
          <div className="message-body"><div className="message-role">{m.role}</div><div className="markdown"><ReactMarkdown>{m.content}</ReactMarkdown></div>{m.role === "assistant" && <div className="message-meta">{m.model_name || ""}{m.latency ? ` · ${m.latency.toFixed(2)}s` : ""}</div>}</div>
        </article>)}
      </div>
      {lastResponse?.sources?.length ? <div className="sources-strip"><div className="eyebrow">Sources returned by backend</div><div className="source-grid">{lastResponse.sources.map((s,i)=><details key={i} className="source-card"><summary>Source {i+1}</summary><pre>{JSON.stringify(s,null,2)}</pre></details>)}</div></div> : null}
      <form className="composer" onSubmit={submit}><textarea value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault(); void submit();}}} placeholder="Ask a question about your enterprise knowledge…" rows={2}/><button className="primary-button" disabled={busy || !input.trim()}>{busy ? "Thinking…" : <><Send size={16}/> Send</>}</button></form>
    </section>
  </div>;
}
