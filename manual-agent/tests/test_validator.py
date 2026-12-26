import pytest

from agent.errors import DecisionError
from agent.reasoning import parse_decision
from agent.validator import validate_decision


def test_valid_lookup():
    validate_decision({"action": "lookup_isolation_level", "arguments": {"name": "serializable"}})
    validate_decision({"action": "lookup_anomaly", "arguments": {"name": "dirty-read"}})


@pytest.mark.parametrize("decision", [
    {"action": "delete_files", "arguments": {}},
    {"action": "lookup_isolation_level", "arguments": {}},
    {"action": "lookup_isolation_level", "arguments": {"name": 42}},
    {"action": "finish"},
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)


def test_bad_json_is_decision_error():
    with pytest.raises(DecisionError):
        parse_decision("not a json")
