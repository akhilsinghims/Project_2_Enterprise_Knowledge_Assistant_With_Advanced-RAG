# Demonstration Script

A 5 to 7 minute walkthrough that shows every functional requirement.

## 1. Setup and ingestion (1 min)

1. Show `.env.example` and explain that the LLM and embedding providers are chosen by environment variables.
2. Run `python -m src.ingest`. Point out one log line per file, the chunk count, and the summary line.
3. Optional: drop an empty `.txt` file into `data/` and re-run to show it is skipped without stopping ingestion.

## 2. Start the app (30 s)

Run `streamlit run app.py`. Show the sidebar: provider and model, indexed documents and chunk count, example questions, Clear conversation.

## 3. Grounded answer with citations (1 min)

Ask: *What is the airline ticket cancellation policy?*
Show the `[n]` markers in the answer and the `Sources:` line. Open **Retrieved sources** and explain the rerank score and the "Found by: vector, bm25" label.

## 4. Conversational memory (1 min)

Ask: *What about partial refunds on multi-leg itineraries?*
In the sources panel, show **Searched as:**, the standalone question rewritten from the conversation history.

## 5. Hybrid search value (1 min)

Ask: *What does error NDC-ERR-1042 mean and how should we handle it?*
Explain that exact codes are where BM25 helps vector search. In the application log, show the line
`Hybrid retrieval: vector=10 bm25=10 fused=... (in both=...)`.

## 6. Hallucination handling (30 s)

Ask: *Who won the football world cup in 2022?*
The reranker finds nothing above the relevance threshold, so the LLM is not called and the assistant replies that the information was not found. The log shows `Reranked ... -> 0 kept`.

## 7. Reset and error handling (1 min)

1. Click **Clear conversation**; the history and memory are cleared.
2. Stop the app, rename `vector_store/`, start again: the UI explains that ingestion must be run.
3. Remove the API key from `.env`: the UI shows a configuration message instead of a stack trace.

## 8. Tests (30 s)

Run `pytest` to show the offline test suite (fake LLM and embeddings, no network).
