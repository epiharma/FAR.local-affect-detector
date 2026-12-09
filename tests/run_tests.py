"""Run deterministic tests against sibling source checkouts, without installing."""
import sys
import unittest
import runpy
from pathlib import Path

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    sys.path[:0] = [str(root / name / 'src') for name in (
        'FAR.contracts', 'FAR.clock', 'FAR.local-affect-detector')]
    suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent))
    contracts_tests=root/'FAR.contracts'/'tests'
    suite.addTests(unittest.defaultTestLoader.discover(
        str(contracts_tests),pattern='test_sensory.py',top_level_dir=str(contracts_tests)))
    original_clock=runpy.run_path(str(contracts_tests/'test_clock.py'))
    suite.addTest(unittest.FunctionTestCase(
        original_clock['test_semantic_integer_types_and_structural_read_only_clock']))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
