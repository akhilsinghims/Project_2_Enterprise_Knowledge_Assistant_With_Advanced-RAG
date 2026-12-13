"""Pydantic models passed between the retrieval pipeline and the UI."""

from pydantic import BaseModel, Field


class RetrievedChunk(BaseModel):
    """One chunk of a source document with the scores it collected along the pipeline."""

    chunk_id: str
    text: str
    source: str
    page: int | None = None
    fusion_score: float = 0.0
    rerank_score: float | None = None
    retrievers: list[str] = Field(default_factory=list, description="Retrievers that returned this chunk.")

    @property
    def citation(self) -> str:
        """Human-readable citation, for example 'Airline_Ticketing_SOP.pdf (p. 2)'."""
        return f"{self.source} (p. {self.page})" if self.page else self.source


class AnswerResult(BaseModel):
    """The assistant's reply to one user turn."""

    question: str
    standalone_question: str
    answer: str
    sources: list[str] = Field(default_factory=list)
    chunks: list[RetrievedChunk] = Field(default_factory=list)
    found: bool = True


class IngestionReport(BaseModel):
    """Summary of one ingestion run."""

    loaded: list[str] = Field(default_factory=list)
    skipped: dict[str, str] = Field(default_factory=dict)
    chunk_count: int = 0

    @property
    def summary(self) -> str:
        return f"loaded={len(self.loaded)} skipped={len(self.skipped)} chunks={self.chunk_count}"
