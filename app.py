"""Streamlit chat UI for the Travel & Hospitality Domain Knowledge Assistant.

Run with: streamlit run app.py
"""

import logging

import streamlit as st
from pydantic import ValidationError

from src.config import ConfigError, Settings, get_settings
from src.ingest import IndexNotFoundError, read_manifest
from src.llm import LLMError
from src.logging_setup import setup_logging
from src.memory import ConversationMemory
from src.rag_pipeline import KnowledgeAssistant
from src.schemas import AnswerResult

logger = logging.getLogger("app")

EXAMPLE_QUESTIONS = (
    "What is the airline ticket cancellation policy?",
    "What about partial refunds on multi-leg itineraries?",
    "What does error NDC-ERR-1042 mean and how should we handle it?",
    "How many qualifying nights are needed for Gold tier?",
    "Can card numbers be stored in PNR remarks?",
    "What are the onboarding steps in the first 30 days?",
)

st.set_page_config(page_title="Travel Knowledge Assistant", layout="wide")


@st.cache_resource(show_spinner="Loading knowledge base and models...")
def load_assistant(_settings: Settings) -> KnowledgeAssistant:
    """Build the assistant once per process; heavy models and the index stay in memory."""
    return KnowledgeAssistant.from_settings(_settings)


def init_session(settings: Settings) -> None:
    """Create per-browser-session chat state."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "memory" not in st.session_state:
        st.session_state.memory = ConversationMemory(settings.memory_window)


def reset_conversation() -> None:
    """Clear the displayed chat and the conversation memory."""
    st.session_state.messages = []
    st.session_state.memory.clear()


def render_sources(message: dict) -> None:
    """Show the citation line and the retrieved chunks under an assistant answer."""
    if message.get("sources"):
        st.markdown("**Sources:** " + ", ".join(message["sources"]))
    chunks = message.get("chunks") or []
    if not chunks:
        return
    with st.expander(f"Retrieved sources ({len(chunks)} passages after reranking)"):
        if message.get("standalone") and message["standalone"] != message.get("question"):
            st.caption(f"Searched as: {message['standalone']}")
        for i, chunk in enumerate(chunks, start=1):
            st.markdown(
                f"**[{i}] {chunk['citation']}**  \n"
                f"Rerank score: {chunk['rerank_score']:.2f} | Found by: {', '.join(chunk['retrievers'])}"
            )
            snippet = chunk["text"] if len(chunk["text"]) <= 400 else chunk["text"][:400] + "..."
            st.text(snippet)


def to_message(result: AnswerResult) -> dict:
    """Convert a pipeline result into a plain dict for session state."""
    return {
        "role": "assistant",
        "content": result.answer,
        "question": result.question,
        "standalone": result.standalone_question,
        "sources": result.sources,
        "chunks": [
            {"citation": c.citation, "text": c.text, "rerank_score": c.rerank_score or 0.0, "retrievers": c.retrievers}
            for c in result.chunks
        ],
    }


def render_sidebar(settings: Settings) -> str | None:
    """Draw the sidebar and return an example question if one was clicked."""
    clicked = None
    with st.sidebar:
        st.header("Knowledge Assistant")
        st.caption("Coforge Tour & Travel Domain Service Line")
        st.button("Clear conversation", on_click=reset_conversation, type="primary", use_container_width=True)

        st.subheader("Configuration")
        st.markdown(
            f"- LLM: `{settings.llm_provider}` / `{settings.llm_model}`\n"
            f"- Embeddings: `{settings.embedding_model}`\n"
            f"- Reranker: `{settings.reranker_model}`"
        )
        try:
            manifest = read_manifest(settings.vector_store_dir)
            st.markdown(f"- Indexed documents: **{len(manifest['documents'])}**\n- Chunks: **{manifest['chunk_count']}**")
            with st.expander("Indexed documents"):
                for name in manifest["documents"]:
                    st.markdown(f"- {name}")
        except IndexNotFoundError:
            st.warning("No index found.")

        st.subheader("Example questions")
        for question in EXAMPLE_QUESTIONS:
            if st.button(question, use_container_width=True):
                clicked = question
    return clicked


def answer(assistant: KnowledgeAssistant, question: str) -> None:
    """Run one turn and append the user and assistant messages to the chat."""
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the knowledge base..."):
                result = assistant.ask(question, st.session_state.memory)
        except ValueError as exc:
            st.warning(str(exc))
            st.session_state.messages.pop()
            return
        except LLMError:
            st.error("The language model is not responding right now. Check your API key or network and try again.")
            st.session_state.messages.pop()
            return
        except Exception:
            logger.exception("Unexpected error while answering")
            st.error("Something went wrong while answering. Please try again; details are in the application log.")
            st.session_state.messages.pop()
            return
        message = to_message(result)
        st.markdown(message["content"])
        render_sources(message)
    st.session_state.messages.append(message)


def main() -> None:
    try:
        settings = get_settings()
    except (ValidationError, ValueError) as exc:
        st.error(f"Invalid configuration in .env: {exc}")
        st.stop()
    setup_logging(settings.log_level)
    init_session(settings)
    clicked = render_sidebar(settings)

    st.title("Travel & Hospitality Domain Knowledge Assistant")
    st.caption("Answers come only from the indexed Coforge Tour & Travel knowledge documents, with sources.")

    try:
        assistant = load_assistant(settings)
    except IndexNotFoundError:
        st.error("The knowledge base index has not been built yet. Run `python -m src.ingest`, then reload this page.")
        st.stop()
    except ConfigError as exc:
        st.error(f"Configuration problem: {exc}")
        st.stop()
    except Exception:
        logger.exception("Failed to load the assistant")
        st.error("The assistant could not start. Check the application log for details.")
        st.stop()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                render_sources(message)

    question = st.chat_input("Ask about airline, hotel, tour, compliance or Coforge practice topics")
    question = question or clicked
    if question is not None:
        answer(assistant, question)


main()
