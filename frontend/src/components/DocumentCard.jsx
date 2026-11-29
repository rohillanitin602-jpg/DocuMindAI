const ICONS = { pdf: "📕", docx: "📘", txt: "📄", png: "🖼️", jpg: "🖼️", jpeg: "🖼️", webp: "🖼️" };
const fmt = (b) => (b > 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`);

export default function DocumentCard({ doc, onDelete, onRetry, selected, onSelect }) {
  const stages = [
    ["Uploaded", true],
    ["Text extracted", doc.status === "ready" || doc.status === "processing"],
    ["Embedded & stored", doc.status === "ready"],
  ];
  return (
    <div className={`glass doc-card ${selected ? "selected" : ""}`}>
      <div className="doc-top">
        {onSelect && doc.status === "ready" && (
          <input type="checkbox" checked={!!selected} onChange={() => onSelect(doc.id)} />
        )}
        <span className="doc-icon">{ICONS[doc.file_type] || "📄"}</span>
        <div className="doc-info">
          <b title={doc.filename}>{doc.filename}</b>
          <small className="muted">{fmt(doc.size_bytes)} · {doc.file_type.toUpperCase()}
            {doc.status === "ready" && ` · ${doc.pages} pg · ${doc.chunks} chunks`}</small>
        </div>
        <span className={`badge ${doc.status}`}>{doc.status}</span>
      </div>
      {doc.status !== "failed" && (
        <ul className="stages">
          {stages.map(([label, done]) => (
            <li key={label} className={done ? "done" : ""}>{done ? "✓" : "○"} {label}</li>
          ))}
        </ul>
      )}
      {(doc.status === "pending" || doc.status === "processing") && <div className="progress"><span /></div>}
      {doc.status === "failed" && <p className="error-text">{doc.error || "Processing failed"}</p>}
      <div className="doc-actions">
        {doc.status === "failed" && onRetry && <button className="btn small" onClick={() => onRetry(doc.id)}>Retry</button>}
        {onDelete && <button className="btn small danger" onClick={() => onDelete(doc.id)}>Delete</button>}
      </div>
    </div>
  );
}
