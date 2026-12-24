from uuid import uuid4

from far_contracts import AgentDuration, AgentTimestamp, Clock


def test_semantic_integer_types_and_structural_read_only_clock():
    class ReferenceClock:
        @property
        def timeline_id(self):
            return identity

        def now(self) -> AgentTimestamp:
            return AgentTimestamp(19)

    identity = uuid4()
    clock: Clock = ReferenceClock()
    assert clock.timeline_id == identity
    assert clock.now() == 19
    assert type(AgentTimestamp(0)) is int
    assert type(AgentDuration(7)) is int
    assert not hasattr(clock, "start")
