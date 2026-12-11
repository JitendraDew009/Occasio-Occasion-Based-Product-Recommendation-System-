function OccasionChips({
  occasions = [],
  selectedOccasion,
  onSelect,
}) {
  if (!occasions.length) {
    return null;
  }

  return (
    <div className="occasion-chips">
      {occasions.map((occasion) => (
        <button
          key={occasion}
          type="button"
          className={`occasion-chip ${
            selectedOccasion === occasion ? "active" : ""
          }`}
          onClick={() => onSelect(occasion)}
        >
          {occasion}
        </button>
      ))}
    </div>
  );
}

export default OccasionChips;
