import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function AuthForm({ mode }) {
  const isReg = mode === "register";
  const { login, register } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      await (isReg ? register(form) : login({ email: form.email, password: form.password }));
      nav("/");
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  };

  return (
    <div className="center-screen">
      <div className="auth-wrap">
        <div className="auth-hero">
          <div className="logo big">◈</div>
          <h1>DocuMind <b>AI</b></h1>
          <p>Your private AI document assistant. Upload files, ask questions, get answers with sources.</p>
          <ul><li>🔒 Private per-user workspace</li><li>📄 PDF, images, DOCX, TXT</li><li>✦ Cited answers</li></ul>
        </div>
        <form className="glass auth-card" onSubmit={submit}>
          <h2>{isReg ? "Create account" : "Welcome back"}</h2>
          {isReg && <input placeholder="Full name" value={form.name} onChange={set("name")} required />}
          <input type="email" placeholder="Email" value={form.email} onChange={set("email")} required />
          <input type="password" placeholder="Password (min 8 characters)" minLength={8}
            value={form.password} onChange={set("password")} required />
          {error && <p className="error-text">{error}</p>}
          <button className="btn primary" disabled={busy}>{busy ? "Please wait…" : isReg ? "Sign up" : "Log in"}</button>
          <p className="muted center">
            {isReg ? <>Already have an account? <Link to="/login">Log in</Link></>
              : <>New here? <Link to="/register">Create an account</Link></>}
          </p>
        </form>
      </div>
    </div>
  );
}
