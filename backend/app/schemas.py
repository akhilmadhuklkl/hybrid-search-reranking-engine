from pydantic import BaseModel, Field, field_validator


class Document(BaseModel):
    document_id: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=1, max_length=500)
    text: str = Field(min_length=1, max_length=100_000)
    category: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, max_length=500)

    @field_validator("document_id", "title", "text", "category", "source")
    @classmethod
    def fields_must_contain_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("document fields must contain non-whitespace text")
        return normalized


class Passage(BaseModel):
    passage_id: str
    document_id: str
    title: str
    text: str
    category: str
    source: str
    chunk_index: int = Field(ge=0)


class EvaluationQuery(BaseModel):
    query_id: str
    query: str
    relevant_passage_ids: list[str]


class SearchResult(BaseModel):
    passage: Passage
    score: float
    rank: int = Field(ge=1)
    retrieval_method: str


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    mode: str = Field(default="bm25", pattern="^(bm25|vector|hybrid|reranked)$")
    limit: int = Field(default=5, ge=1, le=50)

    @field_validator("query")
    @classmethod
    def query_must_contain_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("query must contain non-whitespace text")
        return normalized


class SearchResponse(BaseModel):
    query: str
    mode: str
    results: list[SearchResult]
    latency_ms: float


class IndexRequest(BaseModel):
    documents: list[Document] = Field(min_length=1)


class IndexResponse(BaseModel):
    documents_indexed: int
    passages_indexed: int
    total_documents: int
    total_passages: int


class StatsResponse(BaseModel):
    documents: int
    passages: int


class CapabilitiesResponse(BaseModel):
    bm25: bool
    vector: bool
    hybrid: bool
    reranked: bool


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class RootResponse(BaseModel):
    message: str


class DocumentSummary(BaseModel):
    document_id: str
    title: str
    category: str
    source: str


class DocumentsResponse(BaseModel):
    documents: list[DocumentSummary]


class DeleteDocumentResponse(BaseModel):
    document_id: str
    deleted: bool
    total_documents: int
    total_passages: int


class EvaluationRequest(BaseModel):
    mode: str = Field(default="bm25", pattern="^(bm25|vector|hybrid|reranked)$")
    limit: int = Field(default=5, ge=1, le=50)


class EvaluationResponse(BaseModel):
    mode: str
    query_count: int
    recall_at_k: float
    mrr: float
    p95_latency_ms: float
    zero_result_queries: int


class EvaluationComparisonResponse(BaseModel):
    results: list[EvaluationResponse]
