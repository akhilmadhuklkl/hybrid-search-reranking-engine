"use client";

import { FormEvent, useEffect, useRef, useState } from "react";

type SearchResult = {
  passage: { passage_id: string; title: string; text: string; category: string; source: string };
  score: number;
  rank: number;
  retrieval_method: string;
};
type Metrics = { mode: string; query_count: number; recall_at_k: number; mrr: number; p95_latency_ms: number; zero_result_queries: number };
type Comparison = { results: Metrics[] };
type Capabilities = Record<string, boolean>;
type CorpusStats = { documents: number; passages: number };
type DocumentSummary = { document_id: string; title: string; category: string; source: string };
type FullDocument = DocumentSummary & { text: string };

const modes = [
  ["bm25", "Keyword", "Exact terms and codes"],
  ["vector", "Semantic", "Meaning and intent"],
  ["hybrid", "Hybrid", "Keyword + semantic"],
  ["reranked", "Reranked", "Best final ordering"],
];
const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8015";
const apiUrl = (path: string) => `${API_URL}${path}`;

function apiErrorMessage(detail: unknown, fallback: string): string {
  if (typeof detail === "string" && detail.trim()) return detail;
  if (Array.isArray(detail)) {
    const messages = detail.map((item) => {
      if (typeof item === "object" && item !== null && "msg" in item) return String(item.msg);
      return String(item);
    }).filter(Boolean);
    if (messages.length) return messages.join(" ");
  }
  return fallback;
}

export default function Home() {
  const [query, setQuery] = useState("");
  const [recentQueries, setRecentQueries] = useState<string[]>([]);
  const [mode, setMode] = useState("bm25");
  const [limit, setLimit] = useState(5);
  const [preferencesHydrated, setPreferencesHydrated] = useState(false);
  const [results, setResults] = useState<SearchResult[]>([]);
  const [copiedPassageId, setCopiedPassageId] = useState<string | null>(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [searchLatency, setSearchLatency] = useState<number | null>(null);
  const [linkCopied, setLinkCopied] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [metricsLoading, setMetricsLoading] = useState(false);
  const [document, setDocument] = useState({ documentId: "", title: "", category: "", source: "", text: "" });
  const [indexing, setIndexing] = useState(false);
  const [indexMessage, setIndexMessage] = useState("");
  const [capabilities, setCapabilities] = useState<Capabilities>({ bm25: true });
  const [apiOnline, setApiOnline] = useState(false);
  const [apiVersion, setApiVersion] = useState("");
  const [apiChecking, setApiChecking] = useState(true);
  const [comparison, setComparison] = useState<Comparison | null>(null);
  const [comparisonLoading, setComparisonLoading] = useState(false);
  const [corpusStats, setCorpusStats] = useState<CorpusStats | null>(null);
  const [indexedDocuments, setIndexedDocuments] = useState<DocumentSummary[]>([]);
  const [selectedDocument, setSelectedDocument] = useState<FullDocument | null>(null);
  const [editingDocumentId, setEditingDocumentId] = useState<string | null>(null);
  const [documentCopied, setDocumentCopied] = useState(false);
  const [loadingDocumentId, setLoadingDocumentId] = useState<string | null>(null);
  const [deletingDocumentId, setDeletingDocumentId] = useState<string | null>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);

  async function checkApiStatus() {
    setApiChecking(true);
    try {
      const response = await fetch(apiUrl("/capabilities"));
      if (!response.ok) throw new Error("API unavailable");
      const data = await response.json();
      const healthResponse = await fetch(apiUrl("/health"));
      const healthData = healthResponse.ok ? await healthResponse.json() : null;
      setCapabilities(data);
      setApiVersion(healthData?.version ?? "");
      if (!data[mode]) setMode("bm25");
      setApiOnline(true);
      fetch(apiUrl("/stats")).then((statsResponse) => statsResponse.json()).then((data) => setCorpusStats(data)).catch(() => setCorpusStats(null));
      fetch(apiUrl("/documents")).then((documentsResponse) => documentsResponse.json()).then((data) => setIndexedDocuments(data.documents)).catch(() => setIndexedDocuments([]));
    } catch { setCapabilities({ bm25: true }); setApiVersion(""); setApiOnline(false); }
    finally { setApiChecking(false); }
  }

  useEffect(() => {
    const savedQueries = window.localStorage.getItem("retrieval-lab-recent-queries");
    if (savedQueries) {
      try {
        // This effect hydrates client-only preferences after the server render.
        // eslint-disable-next-line react-hooks/set-state-in-effect
        setRecentQueries(JSON.parse(savedQueries));
      } catch { window.localStorage.removeItem("retrieval-lab-recent-queries"); }
    }
    const params = new URLSearchParams(window.location.search);
    const sharedQuery = params.get("q");
    const sharedMode = params.get("mode");
    const sharedLimit = Number(params.get("limit"));
    const savedMode = window.localStorage.getItem("retrieval-lab-mode");
    const savedLimit = Number(window.localStorage.getItem("retrieval-lab-limit"));
    if (sharedQuery) setQuery(sharedQuery);
    if (sharedMode && modes.some(([value]) => value === sharedMode)) setMode(sharedMode);
    else if (savedMode && modes.some(([value]) => value === savedMode)) setMode(savedMode);
    if ([5, 10, 20].includes(sharedLimit)) setLimit(sharedLimit);
    else if ([5, 10, 20].includes(savedLimit)) setLimit(savedLimit);
    setPreferencesHydrated(true);
    checkApiStatus();
    // The initial hydration intentionally runs once on mount.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    window.localStorage.setItem("retrieval-lab-recent-queries", JSON.stringify(recentQueries));
  }, [recentQueries]);

  useEffect(() => {
    if (!preferencesHydrated) return;
    window.localStorage.setItem("retrieval-lab-mode", mode);
  }, [mode, preferencesHydrated]);

  useEffect(() => {
    if (!preferencesHydrated) return;
    window.localStorage.setItem("retrieval-lab-limit", String(limit));
  }, [limit, preferencesHydrated]);

  useEffect(() => {
    function focusSearch(event: KeyboardEvent) {
      if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      const target = event.target as HTMLElement | null;
      if (target?.tagName === "INPUT" || target?.tagName === "TEXTAREA" || target?.isContentEditable) return;
      event.preventDefault();
      searchInputRef.current?.focus();
    }
    window.addEventListener("keydown", focusSearch);
    return () => window.removeEventListener("keydown", focusSearch);
  }, []);

  useEffect(() => {
    if (!selectedDocument) return;
    function closePreview(event: KeyboardEvent) {
      if (event.key === "Escape") setSelectedDocument(null);
    }
    window.addEventListener("keydown", closePreview);
    return () => window.removeEventListener("keydown", closePreview);
  }, [selectedDocument]);

  async function handleSearch(event: FormEvent) {
    event.preventDefault();
    const normalizedQuery = query.trim();
    if (!normalizedQuery) {
      setError("Enter a question or phrase to search the knowledge base.");
      setResults([]);
      setSearchLatency(null);
      return;
    }
    setLoading(true);
    setError("");
    try {
      const response = await fetch(apiUrl("/search"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: normalizedQuery, mode, limit }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data.detail, "Search failed"));
      setResults(data.results);
      setHasSearched(true);
      setSearchLatency(data.latency_ms);
      const searchParams = new URLSearchParams({ q: normalizedQuery, mode, limit: String(limit) });
      window.history.replaceState(null, "", `${window.location.pathname}?${searchParams.toString()}`);
      setRecentQueries((current) => [normalizedQuery, ...current.filter((item) => item !== normalizedQuery)].slice(0, 5));
    } catch (searchError) {
      setResults([]);
      setHasSearched(false);
      setSearchLatency(null);
      setError(searchError instanceof Error ? searchError.message : "Could not reach the search API");
    } finally {
      setLoading(false);
    }
  }

  function selectMode(nextMode: string) {
    setMode(nextMode);
    setMetrics(null);
  }

  function clearSearch() {
    setQuery("");
    setResults([]);
    setHasSearched(false);
    setSearchLatency(null);
    setError("");
    setCopiedPassageId(null);
    setLinkCopied(false);
    window.history.replaceState(null, "", window.location.pathname);
  }

  async function copySearchLink() {
    try {
      await navigator.clipboard.writeText(window.location.href);
      setLinkCopied(true);
      window.setTimeout(() => setLinkCopied(false), 1800);
    } catch {
      setError("Could not copy the search link. Please copy the browser address manually.");
    }
  }

  async function copyPassage(result: SearchResult) {
    try {
      await navigator.clipboard.writeText(`${result.passage.title}\n\n${result.passage.text}`);
      setCopiedPassageId(result.passage.passage_id);
      window.setTimeout(() => setCopiedPassageId(null), 1800);
    } catch {
      setError("Could not copy this passage. Please select the text manually.");
    }
  }

  function clearDocumentForm() {
    setDocument({ documentId: "", title: "", category: "", source: "", text: "" });
    setEditingDocumentId(null);
    setIndexMessage("");
    setError("");
  }

  async function runEvaluation() {
    setMetricsLoading(true);
    setError("");
    try {
      const response = await fetch(apiUrl("/evaluation/run"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mode, limit }) });
      const data = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data.detail, "Evaluation failed"));
      setMetrics(data);
    } catch (evaluationError) {
      setError(evaluationError instanceof Error ? evaluationError.message : "Could not run evaluation");
    } finally { setMetricsLoading(false); }
  }

  function downloadEvaluation() {
    if (!metrics) return;
    const report = { ...metrics, result_limit: limit, exported_at: new Date().toISOString() };
    const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }));
    const link = window.document.createElement("a");
    link.href = url;
    link.download = `retrieval-${metrics.mode}-evaluation.json`;
    link.click();
    URL.revokeObjectURL(url);
  }

  function downloadComparison() {
    if (!comparison) return;
    const report = { result_limit: limit, exported_at: new Date().toISOString(), results: comparison.results };
    const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }));
    const link = window.document.createElement("a");
    link.href = url;
    link.download = "retrieval-strategy-comparison.json";
    link.click();
    URL.revokeObjectURL(url);
  }

  async function indexDocument(event: FormEvent) {
    event.preventDefault();
    setIndexing(true); setIndexMessage(""); setError("");
    try {
      const response = await fetch(apiUrl("/documents/index"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ documents: [{ document_id: document.documentId.trim(), title: document.title, category: document.category, source: document.source, text: document.text }] }) });
      const data = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data.detail, "Indexing failed"));
      const passageLabel = `${data.passages_indexed} searchable passage${data.passages_indexed === 1 ? "" : "s"}`;
      setIndexMessage(`${editingDocumentId ? "Document updated" : `${data.documents_indexed} document indexed`} with ${passageLabel}. Total corpus: ${data.total_documents} documents · ${data.total_passages} passages.`);
      setCorpusStats({ documents: data.total_documents, passages: data.total_passages });
      fetch(apiUrl("/documents")).then((documentsResponse) => documentsResponse.json()).then((documentsData) => setIndexedDocuments(documentsData.documents)).catch(() => undefined);
      setDocument({ documentId: "", title: "", category: "", source: "", text: "" });
      setEditingDocumentId(null);
    } catch (indexError) { setError(indexError instanceof Error ? indexError.message : "Could not index document"); }
    finally { setIndexing(false); }
  }

  async function compareModes() {
    setComparisonLoading(true); setError("");
    try {
      const response = await fetch(apiUrl("/evaluation/compare"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ limit }) });
      const data = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data.detail, "Comparison failed"));
      setComparison(data);
    } catch (comparisonError) { setError(comparisonError instanceof Error ? comparisonError.message : "Could not compare search modes"); }
    finally { setComparisonLoading(false); }
  }

  async function deleteDocument(documentId: string) {
    if (!window.confirm("Remove this document from the searchable corpus?")) return;
    setDeletingDocumentId(documentId);
    setError("");
    try {
      const response = await fetch(apiUrl(`/documents/${encodeURIComponent(documentId)}`), { method: "DELETE" });
      const data = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data.detail, "Deletion failed"));
      setIndexedDocuments((current) => current.filter((item) => item.document_id !== documentId));
      setCorpusStats({ documents: data.total_documents, passages: data.total_passages });
      setIndexMessage(`Removed ${documentId} from the searchable corpus.`);
    } catch (deleteError) { setError(deleteError instanceof Error ? deleteError.message : "Could not delete document"); }
    finally { setDeletingDocumentId(null); }
  }

  async function viewDocument(documentId: string) {
    setLoadingDocumentId(documentId);
    setError("");
    try {
      const response = await fetch(apiUrl(`/documents/${encodeURIComponent(documentId)}`));
      const data = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data.detail, "Could not load document"));
      setSelectedDocument(data);
    } catch (viewError) {
      setError(viewError instanceof Error ? viewError.message : "Could not load document");
    } finally { setLoadingDocumentId(null); }
  }

  async function copyDocument() {
    if (!selectedDocument) return;
    try {
      await navigator.clipboard.writeText(`${selectedDocument.title}\n\n${selectedDocument.text}`);
      setDocumentCopied(true);
      window.setTimeout(() => setDocumentCopied(false), 1800);
    } catch {
      setError("Could not copy this document. Please select the text manually.");
    }
  }

  function editDocument() {
    if (!selectedDocument) return;
    setDocument({ documentId: selectedDocument.document_id, title: selectedDocument.title, category: selectedDocument.category, source: selectedDocument.source, text: selectedDocument.text });
    setEditingDocumentId(selectedDocument.document_id);
    setSelectedDocument(null);
    window.scrollTo({ top: window.document.body.scrollHeight, behavior: "smooth" });
  }

  return (
    <main className="shell">
      <header className="topbar"><div className="brand-mark">⌁</div><span>RETRIEVAL LAB</span>{apiChecking ? <span className="status-dot" role="status" aria-live="polite">● Checking API...</span> : apiOnline ? <span className="status-dot online" role="status" aria-live="polite">● {capabilities.reranked ? "AI-ready" : "BM25-ready"}{apiVersion && ` · v${apiVersion}`}</span> : <button className="status-dot offline retry-status" type="button" onClick={checkApiStatus} role="status" aria-live="polite">● API offline · Retry</button>}</header>
      <section className="hero">
        <div className="eyebrow">HYBRID SEARCH + RERANKING ENGINE</div>
        <h1>Find the right passage <em>faster.</em></h1>
        <p className="hero-copy">Search across your knowledge base with exact matching, semantic understanding, and relevance-aware ranking.</p>
        <form className="search-box" onSubmit={handleSearch}>
          <span className="search-icon">⌕</span>
          <input ref={searchInputRef} value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Ask about refunds, error codes, account settings..." aria-label="Search query" title="Press / to focus the search box" />
          {!query && <kbd className="search-shortcut">/</kbd>}
          {query && <button className="clear-search" type="button" onClick={clearSearch} aria-label="Clear search">×</button>}
          <button type="submit" title={!apiOnline ? "Connect the backend API before searching" : undefined} disabled={loading || !apiOnline || apiChecking}>{loading ? "Searching..." : apiChecking ? "Checking API..." : apiOnline ? "Search" : "API offline"}<span>↗</span></button>
        </form>
        <div className="mode-row"><span className="mode-label">SEARCH MODE</span>{modes.map(([value, label, hint]) => <button key={value} type="button" disabled={!capabilities[value]} title={!capabilities[value] ? "Enable the AI profile to use this mode" : hint} className={mode === value ? "mode active" : "mode"} onClick={() => selectMode(value)}><strong>{label}{!capabilities[value] && " · soon"}</strong><small>{hint}</small></button>)}<label className="limit-control">RESULTS<select value={limit} onChange={(event) => setLimit(Number(event.target.value))} aria-label="Number of results"><option value={5}>5</option><option value={10}>10</option><option value={20}>20</option></select></label></div>
        {recentQueries.length > 0 && <div className="recent-searches"><span className="mode-label">RECENT SEARCHES</span>{recentQueries.map((item) => <button key={item} type="button" onClick={() => setQuery(item)}>{item}</button>)}<button className="clear-history" type="button" onClick={() => setRecentQueries([])}>Clear</button></div>}
      </section>
      <section className="results-section" aria-busy={loading}>
        <div className="section-heading" aria-live="polite"><div><span className="eyebrow">RESULTS</span><h2>{results.length ? `${results.length} passages found` : "Ready when you are"}</h2>{searchLatency !== null && <small className="metrics-mode">Completed in {searchLatency.toFixed(1)} ms</small>}</div><div className="section-actions">{hasSearched && <button className="text-button" type="button" onClick={copySearchLink}>{linkCopied ? "Link copied" : "Copy link"}</button>}<span className="pill">{mode.toUpperCase()}</span></div></div>
        {error && <div className="notice error" role="alert">{error}</div>}
        {!results.length && !error && <div className="empty"><div className="empty-icon">{hasSearched ? "⌕" : "✦"}</div><h3>{hasSearched ? "No matching passages" : "Search your knowledge base"}</h3><p>{hasSearched ? "Try different keywords, switch search modes, or add this topic to the knowledge base." : "Try “What does payment error P-104 mean?” to see exact-match retrieval in action."}</p></div>}
        <div className="results-list">{results.map((result) => <article className="result-card" key={result.passage.passage_id}><div className="rank">{String(result.rank).padStart(2, "0")}</div><div className="result-body"><div className="result-meta"><span className="tag">{result.passage.category}</span><span>{result.passage.source}</span><span>Score {result.score.toFixed(3)}</span></div><div className="result-title-row"><h3>{result.passage.title}</h3><button className="copy-button" type="button" onClick={() => copyPassage(result)}>{copiedPassageId === result.passage.passage_id ? "Copied" : "Copy"}</button></div><p>{result.passage.text}</p><div className="result-footer"><span>{result.passage.passage_id}</span><span className="method">{result.retrieval_method}</span></div></div></article>)}</div>
      </section>
      <section className="metrics-section">
        <div className="section-heading"><div><span className="eyebrow">EVALUATION LAB</span><h2>Measure retrieval quality</h2><small className="metrics-mode">Benchmarking {mode.toUpperCase()} · top {limit}</small></div><div className="section-actions">{metrics && <button className="text-button" type="button" onClick={downloadEvaluation}>Export JSON</button>}<button className="outline-button" title={!apiOnline ? "Connect the backend API before running a benchmark" : undefined} onClick={runEvaluation} disabled={metricsLoading || !apiOnline}>{metricsLoading ? "Running..." : "Run benchmark ↗"}</button></div></div>
        {metrics ? <div className="metrics-grid"><div><span>RECALL@5</span><strong>{(metrics.recall_at_k * 100).toFixed(0)}%</strong><small>{metrics.query_count} benchmark queries</small></div><div><span>MRR</span><strong>{metrics.mrr.toFixed(2)}</strong><small>mean reciprocal rank</small></div><div><span>P95 LATENCY</span><strong>{metrics.p95_latency_ms.toFixed(1)}<i> ms</i></strong><small>slower-request boundary</small></div><div><span>ZERO RESULTS</span><strong>{metrics.zero_result_queries}</strong><small>queries without matches</small></div></div> : <div className="metrics-empty">Run the benchmark to measure the {mode.toUpperCase()} strategy.</div>}
      </section>
      <section className="metrics-section comparison-section">
        <div className="section-heading"><div><span className="eyebrow">STRATEGY COMPARISON</span><h2>Compare what works best</h2><small className="metrics-mode">Same benchmark, different retrieval strategy · top {limit}</small></div><div className="section-actions">{comparison && <button className="text-button" type="button" onClick={downloadComparison}>Export JSON</button>}<button className="outline-button" title={!apiOnline ? "Connect the backend API before comparing modes" : undefined} onClick={compareModes} disabled={comparisonLoading || !apiOnline}>{comparisonLoading ? "Comparing..." : "Compare modes ↗"}</button></div></div>
        {comparison ? <div className="comparison-table-wrap"><table className="comparison-table"><thead><tr><th>MODE</th><th>RECALL@5</th><th>MRR</th><th>P95 LATENCY</th><th>ZERO RESULTS</th></tr></thead><tbody>{comparison.results.map((item) => <tr key={item.mode}><td><strong>{item.mode}</strong></td><td>{(item.recall_at_k * 100).toFixed(0)}%</td><td>{item.mrr.toFixed(2)}</td><td>{item.p95_latency_ms.toFixed(1)} ms</td><td>{item.zero_result_queries}</td></tr>)}</tbody></table></div> : <div className="metrics-empty">Run a comparison to see which retrieval strategy gives the best accuracy and latency balance.</div>}
      </section>
      <section className="metrics-section index-section">
        <div className="section-heading"><div><span className="eyebrow">KNOWLEDGE BASE</span><h2>{editingDocumentId ? "Update document" : "Add a document"}</h2>{corpusStats && <small className="metrics-mode">{corpusStats.documents} documents · {corpusStats.passages} searchable passages</small>}</div><span className="pill">{editingDocumentId ? "EDITING" : "INDEXING"}</span></div>
        <form className="document-form" onSubmit={indexDocument}>
          <div className="form-row"><input required maxLength={200} value={document.documentId} onChange={(event) => setDocument({ ...document, documentId: event.target.value })} placeholder="Stable document ID" aria-label="Document ID" disabled={Boolean(editingDocumentId)} /><input required maxLength={500} value={document.title} onChange={(event) => setDocument({ ...document, title: event.target.value })} placeholder="Document title" aria-label="Document title" /><input required maxLength={100} value={document.category} onChange={(event) => setDocument({ ...document, category: event.target.value })} placeholder="Category" aria-label="Document category" /><input required maxLength={500} value={document.source} onChange={(event) => setDocument({ ...document, source: event.target.value })} placeholder="Source file" aria-label="Document source" /></div>
          <textarea required maxLength={100000} value={document.text} onChange={(event) => setDocument({ ...document, text: event.target.value })} placeholder="Paste the document content to make it searchable..." aria-label="Document content" rows={4} />
          <small className="form-help">Use a stable ID so you can identify or delete this document later. Text supports up to 100,000 characters.</small>
          <div className="form-actions"><span>{indexMessage || (!apiOnline ? "Connect the API to index documents." : "")}</span><div className="form-buttons"><button className="text-button" type="button" onClick={clearDocumentForm} disabled={indexing}>{editingDocumentId ? "Cancel edit" : "Clear"}</button><button className="outline-button" type="submit" title={!apiOnline ? "Connect the backend API before indexing" : undefined} disabled={indexing || !apiOnline}>{indexing ? "Saving..." : editingDocumentId ? "Update document ↗" : "Index document ↗"}</button></div></div>
        </form>
        {indexedDocuments.length > 0 && <div className="document-list"><span className="mode-label">INDEXED DOCUMENTS</span>{indexedDocuments.map((item) => <div className="document-row" key={item.document_id}><div><strong>{item.title}</strong><small>{item.category} · {item.source}</small></div><div className="document-actions"><code>{item.document_id}</code><button className="text-button" type="button" onClick={() => viewDocument(item.document_id)} disabled={!apiOnline || loadingDocumentId !== null || deletingDocumentId !== null}>{loadingDocumentId === item.document_id ? "Loading..." : "View"}</button><button className="delete-document" type="button" onClick={() => deleteDocument(item.document_id)} disabled={!apiOnline || deletingDocumentId !== null}>{deletingDocumentId === item.document_id ? "Deleting..." : "Delete"}</button></div></div>)}</div>}
        {selectedDocument && <div className="document-preview" role="dialog" aria-modal="true" aria-labelledby="document-preview-title"><div className="preview-heading"><div><span className="mode-label">DOCUMENT PREVIEW</span><h3 id="document-preview-title">{selectedDocument.title}</h3></div><div className="section-actions"><button className="text-button" type="button" onClick={copyDocument}>{documentCopied ? "Copied" : "Copy"}</button><button className="text-button" type="button" onClick={editDocument}>Edit</button><button className="text-button" type="button" onClick={() => setSelectedDocument(null)}>Close</button></div></div><p className="preview-meta">{selectedDocument.document_id} · {selectedDocument.category} · {selectedDocument.source}</p><p className="preview-text">{selectedDocument.text}</p></div>}
      </section>
      <footer><span>Built for measurable retrieval quality.</span><span>BM25 · Vectors · RRF · Cross-Encoder</span></footer>
    </main>
  );
}
