export default function Filters({
  sort, setSort,
  position, setPosition,
  onApply
}) {
  return (
    <div style={{
      display: "flex",
      gap: 12,
      alignItems: "center",
      marginTop: 12,
      flexWrap: "wrap"
    }}>
      <label>
        Sort by price:
        <select
          value={sort}
          onChange={(e) => setSort(e.target.value)}
          style={{ marginLeft: 6, padding: 6, borderRadius: 6 }}
        >
          <option value="low">Low → High</option>
          <option value="high">High → Low</option>
        </select>
      </label>

      <label>
        Position:
        <select
          value={position}
          onChange={(e) => setPosition(e.target.value)}
          style={{ marginLeft: 6, padding: 6, borderRadius: 6 }}
        >
          <option value="all">All</option>
          <option value="front">Front</option>
          <option value="rear">Rear</option>
        </select>
      </label>

      <button
        onClick={onApply}
        style={{
          padding: "8px 14px",
          borderRadius: 7,
          border: "1px solid #000",
          background: "white",
          cursor: "pointer"
        }}
      >
        Apply
      </button>
    </div>
  );
}
