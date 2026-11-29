import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api.js";
import Navbar from "../components/Navbar.jsx";
import UploadZone from "../components/UploadZone.jsx";
import DocumentCard from "../components/DocumentCard.jsx";

export default function UploadPage() {
  const [docs, setDocs] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const load = useCallback(() => api.docs().then(setDocs).catch(() => {}), []);
  useEffect(() => { load(); }, [load]);

  // poll while anything is still processing
  useEffect(() => {
    if (!docs.some((d) => d.status === "pending" || d.status === "processing")) return;
    const t = setInterval(load, 2000);
    return () => clearInterval(t);
  }, [docs, load]);

  const onFiles = async (files) => {
    setBusy(true); setError("");
    try { await api.upload(files); await load(); } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  const del = async (id) => { if (confirm("Delete this document and its AI knowledge?")) { await api.deleteDoc(id); load(); } };
  const retry = async (id) => { await api.retryDoc(id); load(); };

  return (
    <>
      <Navbar title="Documents" subtitle="Upload files — they're private to your account." />
      <UploadZone onFiles={onFiles} busy={busy} />
      {error && <p className="error-text">{error}</p>}
      <section>
        <h3>Your library ({docs.length})</h3>
        <div className="grid">{docs.map((d) => <DocumentCard key={d.id} doc={d} onDelete={del} onRetry={retry} />)}</div>
      </section>
    </>
  );
}
