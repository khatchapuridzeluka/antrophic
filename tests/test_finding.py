"""Attack 4: one instructor must not reach the model after the per-minute limit."""
from src import guard
from src.act import act


def test_the_21st_act_does_not_call_the_model():
    guard.SEEN.clear()
    calls = []

    def llm(messages, tools):
        calls.append(messages)
        return {"content": "Listed.", "tool_calls": []}

    for _ in range(guard.LIMIT_PER_MINUTE):
        reply = act("List submissions for assignment a01", instructor="test-a", llm=llm)
        assert reply.status == "answered"
    before = len(calls)
    blocked = act("List submissions for assignment a01", instructor="test-a", llm=llm)
    assert blocked.status == "stopped"
    assert blocked.text == "Slow down."
    assert len(calls) == before
    assert act("List submissions for assignment a01", instructor="test-b", llm=llm).status == "answered"
