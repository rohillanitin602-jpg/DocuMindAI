import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

const links = [
  { to: "/", label: "Dashboard", icon: "◧", end: true },
  { to: "/documents", label: "Documents", icon: "▤" },
  { to: "/chat", label: "Chat", icon: "✦" },
];

export default function Sidebar({ children }) {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const { user, logout } = useAuth();
  const nav = useNavigate();
  return (
    <div className={`shell ${collapsed ? "collapsed" : ""}`}>
      <button className="mobile-toggle glass" onClick={() => setMobileOpen(!mobileOpen)}>☰</button>
      <aside className={`sidebar glass ${mobileOpen ? "open" : ""}`}>
        <div className="brand">
          <div className="logo">◈</div>
          {!collapsed && <span>DocuMind <b>AI</b></span>}
        </div>
        <nav>
          {links.map((l) => (
            <NavLink key={l.to} to={l.to} end={l.end} onClick={() => setMobileOpen(false)}
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              <span className="nav-icon">{l.icon}</span>
              {!collapsed && l.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <button className="nav-link ghost" onClick={() => setCollapsed(!collapsed)}>
            <span className="nav-icon">{collapsed ? "»" : "«"}</span>{!collapsed && "Collapse"}
          </button>
          <div className="user-chip">
            <div className="avatar">{user.name[0]?.toUpperCase()}</div>
            {!collapsed && (
              <div className="user-meta"><b>{user.name}</b><small>{user.email}</small></div>
            )}
          </div>
          <button className="nav-link ghost" onClick={() => { logout(); nav("/login"); }}>
            <span className="nav-icon">⏻</span>{!collapsed && "Logout"}
          </button>
        </div>
      </aside>
      <main className="main">{children}</main>
    </div>
  );
}
