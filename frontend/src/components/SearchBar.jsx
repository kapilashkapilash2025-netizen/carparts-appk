export default function SearchBar({ query, setQuery, onSearch, loading }) {
  return (
    <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
      <input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search parts (ex: brake pad, rotor...)"
        style={{
          flex: 1,
          padding: "10px 12px",
          borderRadius: 8,
          border: "1px solid #ccc",
          fontSize: 16
        }}
        onKeyDown={(e) => e.key === "Enter" && onSearch()}
      />

      <button
        disabled={loading}
        onClick={() => onSearch()}
        style={{
          padding: "10px 16px",
          borderRadius: 8,
          border: "none",
          background: "#111",
          color: "white",
          fontSize: 16,
          cursor: "pointer"
        }}
      >
        {loading ? "Searching..." : "Search"}
      </button>
    </div>
  );
}
