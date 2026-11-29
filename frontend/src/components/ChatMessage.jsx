import SourceCard from "./SourceCard.jsx";

export default function ChatMessage({ message }) {
  const mine = message.role === "user";
  return (
    <div className={`msg ${mine ? "mine" : "bot"}`}>
      <div className="msg-avatar">{mine ? "You" : "◈"}</div>
      <div className="bubble glass">
        <div className="msg-text">{message.content}</div>
        {!mine && message.sources?.length > 0 && (
          <div className="sources">
            <small className="muted">Sources</small>
            {message.sources.map((s, i) => <SourceCard key={i} source={s} />)}
          </div>
        )}
      </div>
    </div>
  );
}

export function TypingIndicator() {
  return (
    <div className="msg bot">
      <div className="msg-avatar">◈</div>
      <div className="bubble glass typing"><i /><i /><i /></div>
    </div>
  );
}
