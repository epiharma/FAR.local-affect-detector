"""Transport-independent detector sensitivity control."""

from dataclasses import dataclass
from math import isfinite
from typing import Protocol


def _validate_multiplier(value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("sensitivity must be a real-valued int or float")
    try:
        if not isfinite(value) or value <= 0:
            raise ValueError("sensitivity must be finite and strictly positive")
    except OverflowError as error:
        raise ValueError("sensitivity exceeds the float range") from error


@dataclass(frozen=True)
class SensitivityRange:
    """Inclusive detector-owned bounds, both finite and enclosing 1.0."""

    minimum: float
    maximum: float

    def __post_init__(self) -> None:
        _validate_multiplier(self.minimum)
        _validate_multiplier(self.maximum)
        if not self.minimum <= 1.0 <= self.maximum:
            raise ValueError("supported range must include default sensitivity 1.0")

    def clamp(self, requested: float) -> float:
        """Validate a request and limit it to the inclusive bounds."""
        _validate_multiplier(requested)
        return float(min(self.maximum, max(self.minimum, requested)))


class SensitivityControllable(Protocol):
    """Detector-facing port. Fresh detectors start at the default of 1.0."""

    def get_sensitivity_range(self) -> SensitivityRange:
        """Return the inclusive range supported by this detector."""
        ...

    def get_sensitivity(self) -> float:
        """Return the currently applied multiplier."""
        ...

    def set_sensitivity(self, value: float) -> float:
        """Apply a valid request and return the effective multiplier.

        Invalid requests raise TypeError or ValueError and preserve current state.
        Modulation preserves original samples, learned baselines and learning.
        """
        ...
