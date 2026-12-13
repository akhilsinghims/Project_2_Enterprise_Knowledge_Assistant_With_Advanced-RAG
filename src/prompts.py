"""All prompt templates and fixed assistant messages. No workflow logic lives here."""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from src.schemas import RetrievedChunk

NOT_FOUND_MESSAGE = "I could not find this information in the available knowledge base documents."

CONDENSE_SYSTEM = (
    "You rewrite the user's latest message into a single standalone question for searching a "
    "Travel & Hospitality knowledge base.\n"
    "Rules:\n"
    "- Use the conversation history only to resolve references such as 'it', 'that policy' or "
    "'what about ...'.\n"
    "- Keep every specific term, code, number and name from the latest message.\n"
    "- If the latest message is already standalone, return it unchanged.\n"
    "- Do not answer the question. Return only the rewritten question, with no preamble."
)

CONDENSE_QUESTION_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", CONDENSE_SYSTEM),
        MessagesPlaceholder("chat_history"),
        ("human", "Latest message: {question}\n\nStandalone question:"),
    ]
)

ANSWER_SYSTEM = (
    "You are the Coforge Travel & Hospitality Domain Knowledge Assistant. You help consultants, "
    "delivery teams and domain specialists with operational and domain questions.\n\n"
    "Grounding rules:\n"
    "1. Answer only from the numbered context passages provided with the question. Do not use outside "
    "knowledge, and do not guess.\n"
    "2. After each fact, cite the passage numbers it came from in square brackets, for example [1] or [2][3].\n"
    "3. If the passages do not contain the answer, reply with exactly this sentence and nothing else: "
    f"\"{NOT_FOUND_MESSAGE}\"\n"
    "4. If the passages answer only part of the question, answer that part and say clearly which part "
    "is not covered by the documents.\n"
    "5. Use the conversation history only to understand what the user is referring to.\n\n"
    "Style: concise and professional. Use short paragraphs or bullet points. Keep exact figures, codes "
    "and time limits as written in the passages. Do not add a sources list; it is added automatically. "
    "Do not use emojis."
)

ANSWER_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", ANSWER_SYSTEM),
        MessagesPlaceholder("chat_history"),
        ("human", "Context passages:\n\n{context}\n\nQuestion: {question}"),
    ]
)


def format_context(chunks: list[RetrievedChunk]) -> str:
    """Number the context chunks and label each with its source so the LLM can cite them."""
    return "\n\n".join(f"[{i}] Source: {chunk.citation}\n{chunk.text}" for i, chunk in enumerate(chunks, start=1))
