"""Minimal stateful stand-in for a detector on the control plane."""

from far_contracts import SensitivityControllable, SensitivityRange


class ReferenceDetector:
    def __init__(self) -> None:
        self._bounds = SensitivityRange(0.5, 2.0)
        self._effective = 1.0

    def get_sensitivity_range(self) -> SensitivityRange:
        return self._bounds

    def get_sensitivity(self) -> float:
        return self._effective

    def set_sensitivity(self, value: float) -> float:
        self._effective = self._bounds.clamp(value)
        return self._effective


def demonstrate(detector: SensitivityControllable) -> None:
    print("Supported range", detector.get_sensitivity_range())
    print("Initial sensitivity", detector.get_sensitivity())
    print("Effective sensitivity after requesting 3.0", detector.set_sensitivity(3.0))


if __name__ == "__main__":
    demonstrate(ReferenceDetector())
