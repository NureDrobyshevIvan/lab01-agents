"""Тести циклу без звернень до API: рішення моделі підміняє сценарій."""

from agent.loop import run_agent


def scripted(decisions):
    queue = iter(decisions)

    def decide(goal, observations, step, max_steps):
        return next(queue)

    return decide


def test_lookup_then_finish():
    decide = scripted([
        {"action": "lookup_isolation_level", "arguments": {"name": "serializable"},
         "decision_summary": "Потрібні дані про Serializable."},
        {"action": "finish", "arguments": {"answer": "Serializable запобігає всім аномаліям."},
         "decision_summary": "Даних достатньо."},
    ])
    state = run_agent("Що таке Serializable?", decide=decide)
    assert state.stop_reason == "finish"
    assert state.llm_calls == 2
    assert state.observations[0].startswith("serializable:")


def test_both_actions():
    decide = scripted([
        {"action": "lookup_anomaly", "arguments": {"name": "phantom-read"}},
        {"action": "lookup_isolation_level", "arguments": {"name": "serializable"}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Phantom read", decide=decide)
    assert state.observations[0].startswith("phantom-read:")
    assert state.observations[1].startswith("serializable:")
    assert len(state.trace) == 3


def test_stops_at_max_steps():
    def endless(goal, observations, step, max_steps):
        return {"action": "lookup_isolation_level", "arguments": {"name": "read-committed"}}

    state = run_agent("Зациклитися", decide=endless, max_steps=3)
    assert state.stop_reason == "max_steps"
    assert state.step == 3


def test_invalid_action_becomes_observation():
    decide = scripted([
        {"action": "rm_rf", "arguments": {}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Тест", decide=decide)
    assert state.observations[0].startswith("ERROR: unknown action")
    assert state.stop_reason == "finish"


def test_not_found_is_observation():
    decide = scripted([
        {"action": "lookup_isolation_level", "arguments": {"name": "snapshot"}},
        {"action": "finish", "arguments": {"answer": "Даних немає."}},
    ])
    state = run_agent("Опиши Snapshot", decide=decide)
    assert state.observations[0].startswith("NOT_FOUND")
