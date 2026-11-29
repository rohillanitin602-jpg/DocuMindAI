export default function Navbar({ title, subtitle, children }) {
  return (
    <header className="navbar">
      <div>
        <h1>{title}</h1>
        {subtitle && <p className="muted">{subtitle}</p>}
      </div>
      <div className="navbar-actions">{children}</div>
    </header>
  );
}
