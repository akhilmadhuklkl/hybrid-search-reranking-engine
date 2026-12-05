from pydantic import BaseModel, Field


class Document(BaseModel):
    document_id: str
    title: str
    text: str
    category: str
    source: str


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
