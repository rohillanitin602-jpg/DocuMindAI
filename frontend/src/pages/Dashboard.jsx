import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import { api } from "../services/api.js";
import Navbar from "../components/Navbar.jsx";
import TiltCard from "../components/TiltCard.jsx";
import DocumentCard from "../components/DocumentCard.jsx";

const greeting = () => {
  const h = new Date().getHours();
  return h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening";
};

export default function Dashboard() {
  const { user } = useAuth();
  const nav = useNavigate();
  const [docs, setDocs] = useState([]);
  const [chats, setChats] = useState([]);

  useEffect(() => {
    api.docs().then(setDocs).catch(() => {});
    api.chats().then(setChats).catch(() => {});
  }, []);

  const startChat = async () => { const c = await api.createChat(); nav(`/chat/${c.id}`); };

  return (
    <>
      <Navbar title={`${greeting()}, ${user.name.split(" ")[0]} 👋`}
        subtitle="Your knowledge workspace is ready. Upload your documents and let AI find the answers for you.">
        <Link to="/documents" className="btn">Upload document</Link>
        <button className="btn primary" onClick={startChat}>Start new chat</button>
      </Navbar>

      <div className="stats">
        <TiltCard className="stat"><span>Total documents</span><b>{docs.length}</b></TiltCard>
        <TiltCard className="stat"><span>Ready to query</span><b>{docs.filter((d) => d.status === "ready").length}</b></TiltCard>
        <TiltCard className="stat"><span>Chat sessions</span><b>{chats.length}</b></TiltCard>
      </div>

      <section>
        <h3>Recent documents</h3>
        {docs.length === 0 ? <p className="muted">No documents yet. <Link to="/documents">Upload your first one →</Link></p> :
          <div className="grid">{docs.slice(0, 4).map((d) => <DocumentCard key={d.id} doc={d} />)}</div>}
      </section>

      <section>
        <h3>Recent chats</h3>
        {chats.length === 0 ? <p className="muted">No conversations yet.</p> :
          <div className="chat-list">
            {chats.slice(0, 6).map((c) => (
              <Link key={c.id} to={`/chat/${c.id}`} className="glass chat-row">
                <span>✦ {c.title}</span><small className="muted">{new Date(c.created_at + "Z").toLocaleDateString()}</small>
              </Link>
            ))}
          </div>}
      </section>
    </>
  );
}
