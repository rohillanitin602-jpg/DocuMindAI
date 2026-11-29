import { useRef, useState } from "react";

const ACCEPT = ".pdf,.png,.jpg,.jpeg,.webp,.txt,.docx";

export default function UploadZone({ onFiles, busy }) {
  const input = useRef(null);
  const [over, setOver] = useState(false);
  const handle = (list) => { const f = Array.from(list); if (f.length) onFiles(f); };
  return (
    <div
      className={`glass dropzone ${over ? "over" : ""}`}
      onDragOver={(e) => { e.preventDefault(); setOver(true); }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => { e.preventDefault(); setOver(false); handle(e.dataTransfer.files); }}
      onClick={() => input.current.click()}
    >
      <input ref={input} type="file" multiple accept={ACCEPT} hidden
        onChange={(e) => { handle(e.target.files); e.target.value = ""; }} />
      <div className="drop-icon">{busy ? <div className="spinner" /> : "⇪"}</div>
      <p><b>Drag and drop</b> or <span className="link">select files</span></p>
      <small className="muted">PDF, PNG, JPG, WEBP, TXT, DOCX · max 25 MB each</small>
    </div>
  );
}
