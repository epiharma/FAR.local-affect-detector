"""Private computational identities; public affect records live in FAR.contracts."""
from dataclasses import dataclass
from enum import Enum

class _MechanismId(Enum):
    LEVEL='level'
    FREQUENCY='frequency'
    CONCENTRATION='concentration'
    TRANSIENT='transient'
    SHARPNESS='sharpness'
    EXPOSURE='exposure'

@dataclass(frozen=True,slots=True)
class _Contribution:
    value: float
    supported_until_frame: int
