"""Run the demo questions through the real pipeline and save the transcript to docs/sample_qa.md.

Usage (after `python -m src.ingest` and with an LLM configured in .env):
    python scripts/run_sample_queries.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import ConfigError, get_settings  # noqa: E402
from src.ingest import IndexNotFoundError  # noqa: E402
from src.logging_setup import setup_logging  # noqa: E402
from src.memory import ConversationMemory  # noqa: E402
from src.rag_pipeline import KnowledgeAssistant  # noqa: E402

# Each inner list is one conversation, so follow-up questions share memory.
CONVERSATIONS = [
    ["What is the airline ticket cancellation policy?", "What about partial refunds on multi-leg itineraries?"],
    ["What does error NDC-ERR-1042 mean and how should we handle it?"],
    ["How many qualifying nights are needed for Gold tier?", "And what happens if a member falls short?"],
    ["Can card numbers be stored in PNR remarks?"],
    ["What is the cancellation charge for a tour cancelled 20 days before departure?"],
    ["Who won the football world cup in 2022?"],
]


def main() -> None:
    settings = get_settings()
    setup_logging("WARNING")
    try:
        assistant = KnowledgeAssistant.from_settings(settings)
    except (ConfigError, IndexNotFoundError) as exc:
        sys.exit(f"Cannot run sample queries: {exc}")
    lines = [
        "# Sample Questions and Answers",
        "",
        f"Generated with `scripts/run_sample_queries.py` using `{settings.llm_provider}` / `{settings.llm_model}`, "
        f"embeddings `{settings.embedding_model}` and reranker `{settings.reranker_model}`.",
        "",
    ]
    for number, conversation in enumerate(CONVERSATIONS, start=1):
        memory = ConversationMemory(settings.memory_window)
        lines += [f"## Conversation {number}", ""]
        for question in conversation:
            result = assistant.ask(question, memory)
            lines += [f"**Question:** {question}", ""]
            if result.standalone_question != question:
                lines += [f"*Searched as:* {result.standalone_question}", ""]
            lines += [result.answer, ""]
            if result.sources:
                lines += ["Sources: " + ", ".join(result.sources), ""]
            if result.chunks:
                scores = ", ".join(f"{c.citation} ({c.rerank_score:.2f})" for c in result.chunks)
                lines += [f"*Reranked context:* {scores}", ""]
    target = Path("docs/sample_qa.md")
    target.parent.mkdir(exist_ok=True)
    target.write_text("\n".join(lines), encoding="utf-8")
    sys.stdout.write(f"wrote {target}\n")


if __name__ == "__main__":
    main()
