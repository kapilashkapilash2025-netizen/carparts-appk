import { useState } from "react";
import "./App.css";

const API_BASE = "http://127.0.0.1:8000";

const SOURCE_LABELS = {
  partsource_ca: "PartSource",
  canadiantire_ca: "Canadian Tire",
  napa_ca: "NAPA Canada",
  autoshack_ca: "AutoShack",
  partsavatar_ca: "PartsAvatar",
  autopartsway_ca: "AutopartsWay",
};

function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [sortBy, setSortBy] = useState("price_asc");
  const [category, setCategory] = useState("all");
  const [dark, setDark] = useState(false);

  async function handleSearch(e) {
    e && e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}`);
      if (!res.ok) throw new Error("Server error");
      const data = await res.json();
      setResults(data.results || []);
    } catch (err) {
      console.error(err);
      setError("Something went wrong. Please try again.");
      setResults([]);
    } finally {
      setLoading(false);
    }
  }

  function filteredAndSorted() {
    let data = [...results];

    if (category !== "all") {
      const c = category.toLowerCase();
      data = data.filter((item) =>
        (item.title || "").toLowerCase().includes(c)
      );
    }

    if (sortBy === "price_asc") {
      data.sort((a, b) => (a.price_cad || 0) - (b.price_cad || 0));
    } else if (sortBy === "price_desc") {
      data.sort((a, b) => (b.price_cad || 0) - (a.price_cad || 0));
    } else if (sortBy === "source") {
      data.sort((a, b) =>
        (SOURCE_LABELS[a.source] || a.source).localeCompare(
          SOURCE_LABELS[b.source] || b.source
        )
      );
    }

    return data;
  }

  const finalResults = filteredAndSorted();

  return (
    <div className={`app-root ${dark ? "dark" : ""}`}>
      <div className="main-container">
        {/* Top bar */}
        <header className="header">
          <div className="brand">
            <div className="brand-icon">🚗</div>
            <div className="brand-text">
              <div className="brand-title">EXTRA CARE AUTO REPAIRS</div>
              <div className="brand-sub">Spare Parts Price Comparator</div>
            </div>
          </div>

          <button
            type="button"
            className="toggle-theme"
            onClick={() => setDark((d) => !d)}
          >
            {dark ? "☀ Light" : "🌙 Dark"}
          </button>
        </header>

        {/* Hero + Search */}
        <section className="hero-section">
          <h1 className="hero-title">
            Here are the right  <span>spare parts for </span> your car
          </h1>
          <p className="hero-sub">
            
Single search – PartSource, Canadian Tire, NAPA, and rom stores price compare.
          </p>

          <form className="search-wrapper" onSubmit={handleSearch}>
            <div className="search-box">
              <span className="search-icon">🔍</span>
              <input
                type="text"
                placeholder="brake pad, alternator, spark plug…"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
              <button type="submit" disabled={loading}>
                {loading ? "Searching..." : "Search"}
              </button>
            </div>
          </form>

          {/* Quick category filters */}
          <div className="quick-categories">
            <button
              type="button"
              className={category === "all" ? "qc-btn active" : "qc-btn"}
              onClick={() => setCategory("all")}
            >
              All Parts
            </button>
            <button
              type="button"
              className={category === "brake pad" ? "qc-btn active" : "qc-btn"}
              onClick={() => {
                setCategory("brake pad");
                setQuery("brake pad");
                handleSearch();
              }}
            >
              Brake Pads
            </button>
            <button
              type="button"
              className={category === "alternator" ? "qc-btn active" : "qc-btn"}
              onClick={() => {
                setCategory("alternator");
                setQuery("alternator");
                handleSearch();
              }}
            >
              Alternator
            </button>
            <button
              type="button"
              className={category === "spark plug" ? "qc-btn active" : "qc-btn"}
              onClick={() => {
                setCategory("spark plug");
                setQuery("spark plug");
                handleSearch();
              }}
            >
              Spark Plug
            </button>
          </div>
        </section>

        {/* Toolbar */}
        <section className="toolbar">
          <div className="results-count">
            {finalResults.length > 0
              ? `${finalResults.length} results`
              : "No results yet"}
          </div>
          <div className="sort-wrap">
            <label>
              Sort:
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
              >
                <option value="price_asc">Price: Low → High</option>
                <option value="price_desc">Price: High → Low</option>
                <option value="source">Store Name</option>
              </select>
            </label>
          </div>
        </section>

        {/* Error */}
        {error && <div className="error-box">{error}</div>}

        {/* Results grid */}
        <main className="results-area">
          {loading && <div className="info-text">Loading parts…</div>}

          {!loading && finalResults.length === 0 && !error && (
            <div className="info-text">
              ஒரு search செய்து பாருங்க – உதாரணம்: <b>brake pad</b>,{" "}
              <b>alternator</b>, <b>spark plug</b>…
            </div>
          )}

          <div className="cards-grid">
            {finalResults.map((item, i) => (
              <article className="product-card" key={`${item.url}-${i}`}>
                <div className="pc-image">
                  <div className="pc-img-placeholder">🛠</div>
                  <div className="pc-store">
                    {SOURCE_LABELS[item.source] || item.source}
                  </div>
                </div>
                <div className="pc-body">
                  <h3 className="pc-title" title={item.title}>
                    {item.title}
                  </h3>
                  {item.position && (
                    <div className="pc-position">
                      Position: <span>{item.position}</span>
                    </div>
                  )}
                  <div className="pc-price-row">
                    <span className="pc-price">
                      {item.price_text || `$${item.price_cad?.toFixed(2)}`}
                    </span>
                    <span className="pc-price-sub">CAD</span>
                  </div>
                  <div className="pc-actions">
                    <a
                      href={item.url}
                      target="_blank"
                      rel="noreferrer"
                      className="pc-view"
                    >
                      View in store
                    </a>
                    <button
                      type="button"
                      className="pc-cart"
                      onClick={() =>
                        alert(
                          `Demo மட்டும் தான் 🙂\n"${item.title}" compare list-க்கு add பண்ணிட்டோம்.`
                        )
                      }
                    >
                      + Compare
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </div>
        </main>

        <footer className="footer">
          © {new Date().getFullYear()} EXTRA CARE AUTO REPAIRS · Demo Project
        </footer>
      </div>
    </div>
  );
}

export default App;
