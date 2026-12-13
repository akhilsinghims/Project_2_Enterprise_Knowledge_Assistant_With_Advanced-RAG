# Enterprise Knowledge Assistant with Advanced RAG

A Travel & Hospitality Domain Knowledge Assistant for the Coforge Tour and Travel Domain Service Line. Built with Python, LangChain, FAISS, BM25, a cross-encoder reranker and Streamlit.

## Problem Statement

Consultants, delivery teams and domain specialists need fast, reliable answers from internal knowledge documents: airline SOPs, hotel distribution guides, booking policies, compliance rules and practice playbooks. Keyword search misses paraphrased questions. A basic "chat with PDF" app misses exact codes, loses track of follow-up questions, and can make up answers that have no source.

## Solution Overview

The assistant answers questions only from local documents and cites its sources.

- **Ingestion** loads `.pdf`, `.docx`, `.txt` and `.md` files, splits them into chunks, embeds them, and saves a FAISS index together with the BM25 chunk set.
- **Hybrid search** runs FAISS vector search and BM25 keyword search, then merges the two result lists with Reciprocal Rank Fusion (RRF).
- **Reranking** scores each candidate against the question with a cross-encoder. Only the top passages that pass a relevance threshold are kept.
- **Conversational memory** rewrites follow-up questions into standalone questions before retrieval, using a window of recent turns.
- **Grounded answers** cite passages as `[n]`. The `Sources:` line is built in code from the cited chunks' metadata.
- **Hallucination handling:** if no passage is relevant, the LLM is not called and the assistant says the information was not found. The prompt also tells the LLM to give the same reply when the passages do not contain the answer.
- **Streamlit UI** provides the chat, conversation history, a clear button, a retrieved-sources panel and friendly error messages.

## Architecture

```mermaid
flowchart LR
    subgraph Ingestion ["Ingestion (python -m src.ingest)"]
        D[data/*.pdf .docx .txt .md] --> L[Loaders]
        L --> C[Chunking]
        C --> E[Embeddings]
        E --> V[(FAISS index)]
        C --> B[(BM25 corpus)]
    end
    subgraph Query ["Query (streamlit run app.py)"]
        Q[User question] --> M[Condense with chat history]
        M --> VS[Vector search]
        M --> KS[BM25 search]
        V -.-> VS
        B -.-> KS
        VS --> F[RRF fusion]
        KS --> F
        F --> R[Cross-encoder reranking]
        R -->|no relevant passage| NF[Not found reply]
        R -->|top N passages| G[LLM + memory]
        G --> A[Grounded answer + sources]
        A --> UI[Streamlit UI]
        NF --> UI
    end
```

Text version: `Documents -> Loader -> Chunking -> Embeddings -> FAISS` and `User Query -> [Vector Search + BM25] -> RRF -> Reranking -> Relevant Context -> LLM + Memory -> Answer + Sources -> Streamlit UI`.

## Technology Stack

| Area | Choice |
| --- | --- |
| Language | Python 3.11+ |
| Framework | LangChain (loaders, splitter, BM25 retriever, prompts, message history) |
| Vector store | FAISS (`faiss-cpu`), saved locally |
| Keyword search | BM25 (`rank-bm25` via LangChain `BM25Retriever`) |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` (local, free), or OpenAI or Gemini |
| Reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` (local, free) |
| LLM | Gemini, OpenAI or Ollama, selected by `LLM_PROVIDER` |
| Documents | `pypdf`, `python-docx` |
| Config and reliability | `pydantic-settings`, `tenacity`, standard `logging` |
| UI | Streamlit |
| Tests | pytest with a fake LLM and fake embeddings |

## Project Structure

```
.
├── app.py                     Streamlit UI (calls the pipeline only)
├── src/
│   ├── config.py              Settings from environment / .env
│   ├── logging_setup.py       Logging configuration
│   ├── schemas.py             Pydantic models (RetrievedChunk, AnswerResult, IngestionReport)
│   ├── prompts.py             Condense and answer prompts, NOT_FOUND message
│   ├── loaders.py             PDF, DOCX, TXT, MD loaders with per-file error handling
│   ├── ingest.py              Chunking, embeddings, FAISS + BM25 corpus (python -m src.ingest)
│   ├── llm.py                 LLM and embedding factories, retry with tenacity
│   ├── retrieval.py           Vector search, BM25 search, Reciprocal Rank Fusion
│   ├── reranker.py            Cross-encoder reranking and relevance threshold
│   ├── memory.py              Windowed chat history, follow-up question condensation
│   └── rag_pipeline.py        Orchestration and citation building
├── data/                      13 sample knowledge documents (synthetic)
├── docs/                      Demo script, sample Q&A transcript
├── scripts/                   Sample document generator, sample query runner
├── tests/                     Offline unit tests
├── vector_store/              Generated index (git-ignored)
├── requirements.txt           Runtime dependencies
├── requirements-dev.txt       Tests and sample-document generation
└── .env.example               All configuration variables
```

## Setup

For complete step-by-step instructions using Visual Studio Code, including prerequisites, LLM options, testing and troubleshooting, see **[SETUP_AND_RUN_GUIDE.md](SETUP_AND_RUN_GUIDE.md)**.

Requires Python 3.11 or later.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
```

Then edit `.env` and set the LLM provider and its key:

- **Gemini (default):** `LLM_PROVIDER=gemini` and `GOOGLE_API_KEY=...`
- **OpenAI:** `LLM_PROVIDER=openai` and `OPENAI_API_KEY=...`
- **Ollama (fully local, no key):** install Ollama, run `ollama pull llama3.1`, and set `LLM_PROVIDER=ollama`

The first run downloads the embedding and reranker models (about 180 MB in total) from Hugging Face and caches them.

## Environment Variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `LLM_PROVIDER` | `gemini`, `openai` or `ollama` | `gemini` |
| `LLM_MODEL` | Chat model; empty means the provider default | `gemini-2.5-flash` / `gpt-4o-mini` / `llama3.1` |
| `LLM_TEMPERATURE` | Answer temperature | `0.1` |
| `LLM_MAX_RETRIES` | Attempts for transient LLM errors | `3` |
| `GOOGLE_API_KEY`, `OPENAI_API_KEY` | Provider keys | none |
| `OLLAMA_BASE_URL` | Ollama server | `http://localhost:11434` |
| `EMBEDDING_PROVIDER` | `huggingface`, `openai` or `gemini` | `huggingface` |
| `EMBEDDING_MODEL` | Embedding model; empty means the provider default | `sentence-transformers/all-MiniLM-L6-v2` |
| `RERANKER_MODEL` | Cross-encoder model | `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| `DATA_DIR`, `VECTOR_STORE_DIR` | Folders | `data`, `vector_store` |
| `CHUNK_SIZE`, `CHUNK_OVERLAP` | Chunking, in characters | `800`, `120` |
| `VECTOR_TOP_K`, `BM25_TOP_K` | Candidates from each retriever | `10`, `10` |
| `VECTOR_WEIGHT`, `BM25_WEIGHT`, `RRF_K` | Fusion weights and RRF constant | `1.0`, `1.0`, `60` |
| `RERANK_TOP_N` | Passages sent to the LLM | `4` |
| `RERANK_MIN_SCORE` | Minimum cross-encoder score for a passage to count as relevant | `-5.0` |
| `MEMORY_WINDOW` | Previous turns used for follow-ups | `6` |
| `LOG_LEVEL` | Logging level | `INFO` |

If you change `EMBEDDING_PROVIDER` or `EMBEDDING_MODEL`, re-run ingestion. The app refuses to start if the index was built with a different embedding model.

## Running

1. Build the index. Re-run this whenever documents in `data/` change:

   ```powershell
   python -m src.ingest
   ```

2. Start the app and open http://localhost:8501:

   ```powershell
   streamlit run app.py
   ```

3. Run the tests. They work offline, with no API key:

   ```powershell
   pytest
   ```

4. Optional: save a transcript of the demo questions to `docs/sample_qa.md`:

   ```powershell
   python scripts/run_sample_queries.py
   ```

## Sample Input and Output

**Input documents** (`data/`): 4 PDF, 4 DOCX, 2 TXT and 3 MD files. They cover:

- Airline SOPs (ticketing and refunds, GDS/NDC integration, baggage)
- Hospitality (CRS and channel management, loyalty)
- Booking policies (tour operator terms, dynamic packaging and fare rules)
- Compliance (GDPR, PCI-DSS, IATA standards)
- Coforge practice (domain playbook, onboarding runbook, FAQ)

All documents are synthetic sample content written for this project. They are not real Coforge or client material.

**Ingestion output:**

```
INFO    src.loaders: LOADED  Airline_Ticketing_SOP.pdf (3 sections)
...
INFO    src.loaders: LOADED  Travel_Payments_PCI_DSS_Guidelines.docx (1 section)
INFO    __main__: Ingestion complete: loaded=13 skipped=0 chunks=63
```

**Retrieval behaviour measured on the sample data** (cross-encoder score of the top passage):

| Question | Top passage after reranking | Score |
| --- | --- | --- |
| What is the airline ticket cancellation policy? | Airline_Ticketing_SOP.pdf (p. 2), policy TKT-CXL-04 | 8.40 |
| Partial refunds on multi-leg itineraries (standalone form) | Airline_Ticketing_SOP.pdf (p. 2), policy TKT-RFND-07 | 7.26 |
| What does error NDC-ERR-1042 mean? | GDS_NDC_Integration_Guide.pdf (p. 2) | 5.90 |
| How many qualifying nights for Gold tier? | Loyalty_Program_Framework.md | 5.29 |
| What is the capital of France? | none (best score -11.05, below threshold) | not found |

**Conversation example:** "What is the airline ticket cancellation policy?" followed by "What about partial refunds on multi-leg itineraries?" The second question is rewritten into a standalone question before retrieval, and the answer cites `Airline_Ticketing_SOP.pdf (p. 2)`.

**Not-found example:** "Who won the football world cup in 2022?" returns: *I could not find this information in the available knowledge base documents.*

To record full answers from your configured LLM, run `python scripts/run_sample_queries.py`. It writes them to `docs/sample_qa.md`.

## Key Design Decisions

- **Hybrid search with explicit RRF.** Vector search handles paraphrased questions. BM25 handles exact codes such as `NDC-ERR-1042`, `TKT-CXL-04` or `PCI-INC-REMARK`. RRF merges the two lists using ranks only, so the incompatible score scales of the two retrievers don't need normalising. The fusion is written in `src/retrieval.py`, not hidden in a library, so it can be tested and weighted. BM25 hits with no shared terms are dropped.
- **Cross-encoder reranking.** A bi-encoder embeds the question and each passage separately. A cross-encoder reads them together, which is more accurate for final ordering. Running it only on the 10 to 20 fused candidates keeps it fast on a CPU. Its score also works as the relevance gate for hallucination handling.
- **Threshold before generation.** Off-topic questions score around -11 on the sample data, and relevant passages score above 0. A threshold of -5 stops irrelevant questions before any LLM call. This saves cost and removes one way the LLM can hallucinate.
- **Query condensation for memory.** Follow-up questions such as "What about partial refunds?" retrieve poorly on their own. The LLM rewrites them into standalone questions using a window of recent turns. The answer prompt also receives the same history.
- **Citations built in code.** The LLM cites passage numbers, and the `Sources:` line is built from the metadata of those passages. The source list therefore cannot contain a file name the LLM invented.
- **FAISS.** It is local, fast and has no server. The BM25 corpus is saved next to the index from the same chunks, so both retrievers always see identical data. A manifest records the embedding model to catch mismatches.
- **Provider-agnostic configuration.** All models, paths and thresholds come from environment variables. Local Hugging Face embeddings plus Ollama make a fully free, offline setup possible.

## Limitations

- The relevance threshold (`RERANK_MIN_SCORE`) was tuned on the sample documents. A different corpus or reranker model may need a different value.
- Memory is kept per browser session and in process memory. It is lost when the page is reloaded or the server restarts.
- Scanned PDFs without a text layer are skipped. There is no OCR.
- The FAISS docstore is saved with pickle and loaded with `allow_dangerous_deserialization=True`. This is safe only because the index is created locally by this project. Do not load index files from untrusted sources.
- Ingestion is a full rebuild, with no incremental updates. This is fine for hundreds of documents but not for very large collections.
- Answer quality depends on the configured LLM. Small local Ollama models may follow the citation and not-found instructions less reliably.
- The cross-encoder model is trained on English. Non-English documents will rank poorly.
