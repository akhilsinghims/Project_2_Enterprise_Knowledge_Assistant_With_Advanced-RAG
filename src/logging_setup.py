"""One-time logging configuration shared by the ingestion command and the Streamlit app."""

import logging
import os

_LOG_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
_NOISY_LOGGERS = ("httpx", "httpx2", "httpcore", "huggingface_hub", "urllib3", "sentence_transformers", "faiss", "watchdog", "filelock")


def setup_logging(level: str = "INFO") -> None:
    """Configure the root logger once and quieten chatty third-party libraries."""
    root = logging.getLogger()
    if getattr(root, "_knowledge_assistant_configured", False):
        return
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    logging.basicConfig(level=level.upper(), format=_LOG_FORMAT, datefmt="%H:%M:%S")
    for name in _NOISY_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
    root._knowledge_assistant_configured = True  # type: ignore[attr-defined]
