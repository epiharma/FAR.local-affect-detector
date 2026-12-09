# FAR.contracts

## Shared Agent Clock

`AgentTimestamp` and `AgentDuration` are distinct semantic `NewType` wrappers over integer nanoseconds. `Clock` exposes read-only `timeline_id: UUID` and `now() -> AgentTimestamp`. The implementation and controller live in FAR.clock. Core supplies a separate read-only view to consumers. Runtime value validation belongs to concrete clock/snapshot boundaries. Integer resolution does not establish physical accuracy. Compare experience times only within the same timeline. Existing sensitivity APIs remain available.

`far-contracts` provides a typed Python 3.11+ interface for controlling detector sensitivity. Consumers accept a `far_contracts.SensitivityControllable` by dependency injection. Detectors satisfy the protocol by implementing its three methods.

| Method | Contract |
|---|---|
| `get_sensitivity_range()` | Returns a frozen `SensitivityRange(minimum, maximum)` with inclusive, finite, positive bounds containing 1.0. |
| `get_sensitivity()` | Returns the effective multiplier currently applied. A fresh detector starts at 1.0. |
| `set_sensitivity(value)` | Applies a finite positive request and returns the effective multiplier within the advertised bounds. Out-of-range requests clamp to the nearest bound. A subsequent query reflects the applied value until the next change. |

A multiplier above 1.0 increases sensitivity. A multiplier below 1.0 reduces it. Sending 1.0 restores default sensitivity. Each detector owns its bounds and the interpretation of the applied multiplier. Modulation must preserve original sensor data, learned baselines and internal learning mechanisms.

The Python API accepts floats and integers representable as finite floats. Booleans and other types raise `TypeError`. Zero, negative and nonfinite values, and integer overflow raise `ValueError`. A rejected request preserves the previous sensitivity. Detector authors can use `SensitivityRange.clamp(value)` for validation and clamping.

## Try it locally

```sh
python -m pip install -e ".[dev]"
python examples/reference_detector.py
python -m pytest -q
```

[Implementation handoff](docs/implementation.md) · [Proprietary license](LICENSE)
