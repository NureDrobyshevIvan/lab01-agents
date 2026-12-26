from app.agent import root_agent
from app.environment import NOT_FOUND, lookup_anomaly, lookup_isolation_level


def test_existing_level():
    assert lookup_isolation_level("Read Committed").startswith("read-committed:")


def test_unknown_level():
    assert lookup_isolation_level("snapshot").startswith(NOT_FOUND)


def test_anomaly():
    assert lookup_anomaly("dirty_read").startswith("dirty-read:")


def test_agent_has_both_tools():
    names = {tool.__name__ for tool in root_agent.tools}
    assert names == {"lookup_isolation_level", "lookup_anomaly"}
