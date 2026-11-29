export default function SourceCard({ source }) {
  return (
    <div className="source-card" title={source.snippet}>
      <span>📎</span>
      <div>
        <b>{source.filename}</b>
        <small> — Page {source.page}</small>
      </div>
    </div>
  );
}
