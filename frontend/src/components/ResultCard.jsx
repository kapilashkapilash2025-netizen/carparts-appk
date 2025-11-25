export default function ResultCard({ item }) {
  const badgeColor =
    item.source === "autoshack_ca" ? "#e6f7ff" :
    item.source === "partsource_ca" ? "#fff6e6" :
    "#eee";

  const borderColor =
    item.source === "autoshack_ca" ? "#00a3ff" :
    item.source === "partsource_ca" ? "#ff9900" :
    "#999";

  return (
    <a
      href={item.url}
      target="_blank"
      rel="noreferrer"
      style={{
        textDecoration: "none",
        color: "inherit",
        border: `1px solid ${borderColor}`,
        borderRadius: 12,
        padding: 12,
        background: "white",
        display: "block"
      }}
    >
      <div style={{
        display: "inline-block",
        padding: "3px 8px",
        borderRadius: 999,
        fontSize: 12,
        background: badgeColor,
        border: `1px solid ${borderColor}`,
        marginBottom: 8
      }}>
        {item.source}
      </div>

      <h3 style={{ fontSize: 16, margin: "6px 0" }}>
        {item.title}
      </h3>

      {item.position && (
        <p style={{ margin: 0, color: "#555", fontSize: 13 }}>
          Position: {item.position}
        </p>
      )}

      <p style={{ fontWeight: "bold", marginTop: 8 }}>
        {item.price_text}
      </p>
    </a>
  );
}
