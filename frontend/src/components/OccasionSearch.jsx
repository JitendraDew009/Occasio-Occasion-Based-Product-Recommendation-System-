
import { useState } from "react";

function OccasionSearch({
  onSearch,
  isLoading = false,
  initialValue = "",
}) {
  const [occasion, setOccasion] = useState(initialValue);

  function handleSubmit(event) {
    event.preventDefault();

    const trimmedOccasion = occasion.trim();

    if (!trimmedOccasion || isLoading) {
      return;
    }

    onSearch(trimmedOccasion);
  }

  return (
    <form className="occasion-search" onSubmit={handleSubmit}>
      <div className="search-input-wrapper">
        <span className="search-icon" aria-hidden="true">
          ✦
        </span>

        <input
          type="text"
          value={occasion}
          onChange={(event) => setOccasion(event.target.value)}
          placeholder="What's the occasion? Try Birthday, Diwali..."
          aria-label="Enter an occasion"
          maxLength={100}
          disabled={isLoading}
        />

        {occasion && (
          <button
            type="button"
            className="clear-search"
            onClick={() => setOccasion("")}
            aria-label="Clear search"
            disabled={isLoading}
          >
            ×
          </button>
        )}
      </div>

      <button
        type="submit"
        className="search-button"
        disabled={!occasion.trim() || isLoading}
      >
        {isLoading ? "Finding gifts..." : "Find Gifts"}
        <span aria-hidden="true">→</span>
      </button>
    </form>
  );
}

export default OccasionSearch;
