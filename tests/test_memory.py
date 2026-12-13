from langchain_core.language_models.fake_chat_models import FakeListChatModel

from src.memory import ConversationMemory, condense_question
from tests.conftest import fake_llm


def test_memory_window_keeps_recent_turns() -> None:
    memory = ConversationMemory(window_turns=2)
    for i in range(3):
        memory.add_turn(f"q{i}", f"a{i}")
    assert len(memory) == 3
    assert [m.content for m in memory.recent_messages()] == ["q1", "a1", "q2", "a2"]


def test_zero_window_sends_no_history() -> None:
    memory = ConversationMemory(window_turns=0)
    memory.add_turn("q", "a")
    assert memory.recent_messages() == []


def test_clear_resets_memory() -> None:
    memory = ConversationMemory()
    memory.add_turn("q", "a")
    memory.clear()
    assert len(memory) == 0 and memory.recent_messages() == []


def test_condense_without_history_skips_llm() -> None:
    llm = fake_llm()  # no responses: calling it would fail
    assert condense_question(llm, [], "What is the cancellation policy?") == "What is the cancellation policy?"


def test_condense_rewrites_follow_up_using_history() -> None:
    memory = ConversationMemory()
    memory.add_turn("What is the airline ticket cancellation policy?", "Policy TKT-CXL-04 ...")
    llm = fake_llm('"What is the partial refund policy for multi-leg airline tickets?"')
    rewritten = condense_question(llm, memory.recent_messages(), "What about partial refunds on multi-leg itineraries?")
    assert rewritten == "What is the partial refund policy for multi-leg airline tickets?"


def test_condense_falls_back_to_original_on_failure() -> None:
    class BrokenLLM(FakeListChatModel):
        def _call(self, *args, **kwargs):  # type: ignore[override]
            raise ValueError("bad request")

    memory = ConversationMemory()
    memory.add_turn("q", "a")
    assert condense_question(BrokenLLM(responses=["x"]), memory.recent_messages(), "follow up") == "follow up"
