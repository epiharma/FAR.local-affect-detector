"""Read-only Shared Agent Clock boundary from DESIGN-24 Revision 1."""

from typing import NewType, Protocol
from uuid import UUID

AgentTimestamp = NewType("AgentTimestamp", int)
AgentDuration = NewType("AgentDuration", int)


class Clock(Protocol):
    @property
    def timeline_id(self) -> UUID: ...

    def now(self) -> AgentTimestamp: ...
