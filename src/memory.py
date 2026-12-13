"""Conversation memory: windowed chat history and follow-up question condensation."""

import logging

from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_core.output_parsers import StrOutputParser

from src.llm import call_with_retry
from src.prompts import CONDENSE_QUESTION_PROMPT

logger = logging.getLogger(__name__)


class ConversationMemory:
    """Stores the chat as LangChain messages and returns the most recent turns."""

    def __init__(self, window_turns: int = 6) -> None:
        self.window_turns = window_turns
        self._history = InMemoryChatMessageHistory()

    def add_turn(self, question: str, answer: str) -> None:
        """Record one user question and the assistant's answer."""
        self._history.add_user_message(question)
        self._history.add_ai_message(answer)

    def recent_messages(self) -> list[BaseMessage]:
        """Return the last `window_turns` question/answer pairs."""
        if self.window_turns <= 0:
            return []
        return list(self._history.messages[-2 * self.window_turns:])

    def clear(self) -> None:
        """Forget the whole conversation."""
        self._history.clear()

    def __len__(self) -> int:
        return len(self._history.messages) // 2


def condense_question(llm: BaseChatModel, history: list[BaseMessage], question: str, max_attempts: int = 3) -> str:
    """Rewrite a follow-up into a standalone question. Falls back to the original on failure."""
    if not history:
        return question
    chain = CONDENSE_QUESTION_PROMPT | llm | StrOutputParser()
    try:
        rewritten = call_with_retry(lambda: chain.invoke({"chat_history": history, "question": question}), max_attempts)
    except Exception as exc:
        logger.warning("Question condensation failed, using the original question: %s", exc)
        return question
    rewritten = rewritten.strip().strip('"').strip()
    logger.info("Standalone question: %s", rewritten)
    return rewritten or question
