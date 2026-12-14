import pytest

KINDS = ("normal", "below", "edge", "above", "invalid", "missing", "state", "perm")


def case(kind, name, *values):
    """parametrize 행. id는 '<kind>-<name>' (AGENTS.md 5.3)."""
    assert kind in KINDS, kind
    return pytest.param(*values, id=f"{kind}-{name}")
