import math

import pytest

from examples.reference_detector import ReferenceDetector
from far_contracts import SensitivityControllable, SensitivityRange


def test_discovery_default_and_effective_reporting():
    port: SensitivityControllable = ReferenceDetector()
    assert port.get_sensitivity_range() == SensitivityRange(0.5, 2.0)
    assert port.get_sensitivity() == 1.0
    for request, expected in [(0.1, 0.5), (0.75, 0.75), (4, 2.0), (1.25, 1.25), (1, 1)]:
        assert port.set_sensitivity(request) == expected
        assert port.get_sensitivity() == expected


@pytest.mark.parametrize("value", [0, -1, math.nan, math.inf, -math.inf, 10**400])
def test_invalid_multiplier_preserves_state(value):
    detector = ReferenceDetector()
    detector.set_sensitivity(1.5)
    with pytest.raises(ValueError):
        detector.set_sensitivity(value)
    assert detector.get_sensitivity() == 1.5


@pytest.mark.parametrize("value", [True, False, None, "1"])
def test_invalid_types(value):
    with pytest.raises(TypeError):
        ReferenceDetector().set_sensitivity(value)
    with pytest.raises(TypeError):
        SensitivityRange(value, 2)


@pytest.mark.parametrize(
    "bounds", [(2, 1), (2, 3), (0.1, 0.9), (0, 2), (1, math.inf), (math.nan, 2)]
)
def test_invalid_range(bounds):
    with pytest.raises(ValueError):
        SensitivityRange(*bounds)


def test_fixed_sensitivity_range():
    assert SensitivityRange(1, 1).clamp(0.2) == 1.0
