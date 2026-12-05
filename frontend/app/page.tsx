"use client";

import { FormEvent, useState } from "react";

type SearchResult = {
  passage: { passage_id: string; title: string; text: string; category: string; source: string };
  score: number;
  rank: number;
  retrieval_method: string;
};

const modes = [
  ["bm25", "Keyword", "Exact terms and codes"],
  ["vector", "Semantic", "Meaning and intent"],
  ["hybrid", "Hybrid", "Keyword + semantic"],
  ["reranked", "Reranked", "Best final ordering"],
];

export default function Home() {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState("bm25");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSearch(event: FormEvent) {
    event.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError("");
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, mode, limit: 5 }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Search failed");
      setResults(data.results);
    } catch (searchError) {
      setResults([]);
      setError(searchError instanceof Error ? searchError.message : "Could not reach the search API");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <header className="topbar"><div className="brand-mark">⌁</div><span>RETRIEVAL LAB</span><span className="status-dot">● API-ready</span></header>
      <section className="hero">
        <div className="eyebrow">HYBRID SEARCH + RERANKING ENGINE</div>
        <h1>Find the right passage <em>faster.</em></h1>
        <p className="hero-copy">Search across your knowledge base with exact matching, semantic understanding, and relevance-aware ranking.</p>
        <form className="search-box" onSubmit={handleSearch}>
          <span className="search-icon">⌕</span>
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Ask about refunds, error codes, account settings..." aria-label="Search query" />
          <button type="submit" disabled={loading}>{loading ? "Searching..." : "Search"}<span>↗</span></button>
        </form>
        <div className="mode-row"><span className="mode-label">SEARCH MODE</span>{modes.map(([value, label, hint]) => <button key={value} type="button" className={mode === value ? "mode active" : "mode"} onClick={() => setMode(value)}><strong>{label}</strong><small>{hint}</small></button>)}</div>
      </section>
      <section className="results-section">
        <div className="section-heading"><div><span className="eyebrow">RESULTS</span><h2>{results.length ? `${results.length} passages found` : "Ready when you are"}</h2></div><span className="pill">{mode.toUpperCase()}</span></div>
        {error && <div className="notice error">{error}</div>}
        {!results.length && !error && <div className="empty"><div className="empty-icon">✦</div><h3>Search your knowledge base</h3><p>Try “What does payment error P-104 mean?” to see exact-match retrieval in action.</p></div>}
        <div className="results-list">{results.map((result) => <article className="result-card" key={result.passage.passage_id}><div className="rank">{String(result.rank).padStart(2, "0")}</div><div className="result-body"><div className="result-meta"><span className="tag">{result.passage.category}</span><span>{result.passage.source}</span><span>Score {result.score.toFixed(3)}</span></div><h3>{result.passage.title}</h3><p>{result.passage.text}</p><div className="result-footer"><span>{result.passage.passage_id}</span><span className="method">{result.retrieval_method}</span></div></div></article>)}</div>
      </section>
      <footer><span>Built for measurable retrieval quality.</span><span>BM25 · Vectors · RRF · Cross-Encoder</span></footer>
    </main>
  );
}
