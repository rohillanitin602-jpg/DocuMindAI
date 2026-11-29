import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../services/api.js";
import ChatMessage, { TypingIndicator } from "../components/ChatMessage.jsx";

export default function ChatPage() {
  const { chatId } = useParams();
  const nav = useNavigate();
  const [chats, setChats] = useState([]);
  const [docs, setDocs] = useState([]);
  const [selected, setSelected] = useState([]);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [thinking, setThinking] = useState(false);
  const bottom = useRef(null);

  const loadChats = () => api.chats().then(setChats).catch(() => {});
  useEffect(() => { loadChats(); api.docs().then((d) => setDocs(d.filter((x) => x.status === "ready"))); }, []);
  useEffect(() => {
    if (!chatId) { setMessages([]); return; }
    api.messages(chatId).then(setMessages).catch(() => nav("/chat"));
  }, [chatId]);
  useEffect(() => { bottom.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, thinking]);

  const toggle = (id) => setSelected((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));

  const send = async (e) => {
    e.preventDefault();
    const q = input.trim();
    if (!q || thinking) return;
    setInput("");
    let id = chatId;
    if (!id) { const c = await api.createChat(); id = c.id; nav(`/chat/${id}`, { replace: true }); }
    setMessages((m) => [...m, { id: "tmp" + Date.now(), role: "user", content: q }]);
    setThinking(true);
    try {
      const reply = await api.ask(id, q, selected.length ? selected : null);
      setMessages((m) => [...m, reply]);
    } catch (err) {
      setMessages((m) => [...m, { id: "err" + Date.now(), role: "assistant", content: `⚠ ${err.message}` }]);
    } finally { setThinking(false); loadChats(); }
  };

  const removeChat = async (id, ev) => {
    ev.stopPropagation();
    await api.deleteChat(id);
    if (String(id) === chatId) nav("/chat");
    loadChats();
  };

  return (
    <div className="chat-layout">
      <div className="glass chat-side">
        <button className="btn primary full" onClick={() => nav("/chat")}>+ New chat</button>
        <div className="chat-side-list">
          {chats.map((c) => (
            <div key={c.id} className={`chat-item ${String(c.id) === chatId ? "active" : ""}`} onClick={() => nav(`/chat/${c.id}`)}>
              <span>{c.title}</span><button onClick={(e) => removeChat(c.id, e)}>×</button>
            </div>
          ))}
        </div>
        <small className="muted">Search in (all if none selected)</small>
        <div className="doc-filter">
          {docs.length === 0 && <small className="muted">No ready documents</small>}
          {docs.map((d) => (
            <label key={d.id}><input type="checkbox" checked={selected.includes(d.id)} onChange={() => toggle(d.id)} /> {d.filename}</label>
          ))}
        </div>
      </div>

      <div className="glass chat-main">
        <div className="chat-scroll">
          {messages.length === 0 && (
            <div className="empty-chat">
              <div className="logo big">◈</div>
              <h2>Ask anything about your documents</h2>
              <div className="suggestions">
                {["What is this document about?", "Summarize all the uploaded files.", "Make interview questions from these documents."].map((s) =>
                  <button key={s} className="chip" onClick={() => setInput(s)}>{s}</button>)}
              </div>
            </div>
          )}
          {messages.map((m) => <ChatMessage key={m.id} message={m} />)}
          {thinking && <TypingIndicator />}
          <div ref={bottom} />
        </div>
        <form className="chat-input" onSubmit={send}>
          <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask a question about your documents…" />
          <button className="btn primary" disabled={thinking || !input.trim()}>Send ➤</button>
        </form>
      </div>
    </div>
  );
}
