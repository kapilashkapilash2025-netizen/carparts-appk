import ResultCard from "./ResultCard";

export default function ResultsGrid({ results }) {
  if (!results.length) {
    return <p style={{ marginTop: 20 }}>No results yet.</p>;
  }

  return (
    <div style={{
      marginTop: 20,
      display: "grid",
      gridTemplateColumns: "repeat(auto-fill, minmax(250px, 1fr))",
      gap: 12
    }}>
      {results.map((item, idx) => (
        <ResultCard key={item.url + idx} item={item} />
      ))}
    </div>
  );
}
