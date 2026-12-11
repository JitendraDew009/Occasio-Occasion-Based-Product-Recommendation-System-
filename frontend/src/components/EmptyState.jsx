
function EmptyState({ occasion = "" }) {
  return (
    <div className="empty-state">
      <div className="empty-state-icon" aria-hidden="true">
        ✧
      </div>

      <h3>No perfect matches yet</h3>

      <p>
        We couldn't find suitable gifts for "{occasion}".
        Try another occasion or a different search term.
      </p>

      <span className="empty-state-hint">
        Tip: Try Birthday, Wedding, Diwali or Anniversary.
      </span>
    </div>
  );
}

export default EmptyState;
