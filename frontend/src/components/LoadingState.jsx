function LoadingState() {
  return (
    <div className="loading-state" role="status" aria-live="polite">
      <div className="loading-spinner" aria-hidden="true" />

      <h3>Finding something special...</h3>

      <p>
        Exploring our collection to find gifts for your occasion.
      </p>
    </div>
  );
}

export default LoadingState;
