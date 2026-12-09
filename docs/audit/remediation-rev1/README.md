# Correctness remediation evidence

The [remediation report](../audio-pain-detector-correctness-remediation-rev1.md) is the human-readable entry point. All files here are new; original audit and benchmark evidence remain unchanged.

From `C:/Users/xarma/Projects/FAR`, the substantive commands are:

```powershell
python -B FAR.local-affect-detector/tests/run_tests.py
python -B FAR.local-affect-detector/docs/audit/remediation-rev1/verification.py independent after
python -B FAR.local-affect-detector/docs/audit/remediation-rev1/verification.py equivalence before
python -B FAR.local-affect-detector/docs/audit/remediation-rev1/verification.py equivalence after
python -B FAR.local-affect-detector/docs/audit/remediation-rev1/verification.py long_exposure
python -B FAR.local-affect-detector/docs/audit/remediation-rev1/verification.py benchmarks
python -B FAR.local-affect-detector/docs/audit/remediation-rev1/verification.py targeted
```

`commands.json` records exact verification subprocess argv, status and elapsed time. The baseline original test run and audit redirection were executed through `python -B -`; their code loads the original harness via runpy and changes only the isolated function-global output directory, never the source file. Their logs/results are separate from post-remediation results. The equivalent `independent` command is provided in verification.py. The optional `original` mode runs exactly the original 42 cases; post-remediation validation instead ran the unchanged original discovery harness, which discovers all 60 cases.

To reproduce without overwriting this evidence, copy this directory (including `baseline-source`) to another sibling directory under `docs/audit/` first. The verification script derives the workspace root from that depth. `before` selects the archived pre-edit packages in a fresh Python process; `after` selects current source.

| Evidence | Contents |
|---|---|
| `baseline.json` | Initial 297 file hashes, repository states, environment and audit-baseline comparison |
| `baseline-source/` | Exact pre-edit runtime source for independent numerical comparison |
| `before-original-tests.log`, `before-independent/` | Baseline 42 passes and 9 pass / 5 failed audit assertions |
| `after-regression.log`, `independent-after/` | 60 passes and all 14 independent checks passing |
| `targeted-final.log`, `targeted-result.json` | Final targeted 18-method rerun, including extra reset/cursor subcases |
| `test-results-summary.json` | Original case-ID preservation and before/after counts |
| `equivalence-before.json`, `equivalence-after.json`, `numerical-equivalence-result.json` | Ten fixtures and exact semantic hashes, including 3,573 compared states |
| `long-exposure.json`, `long-exposure.log` | Independently derived 40-second onset/count/tolerance and final complete chunk coverage |
| `corrected-performance.json`, `performance-summary.json` | Three mono and three four-channel uninstrumented benchmark runs |
| `production-changes.patch`, `changed-source-ranges.json` | Exact authorized production diff and function ranges |
| `reviewed-artifacts.json` | Actual reviewed authority/evidence paths |
| `integrity-verification.json` | Authorized changes, protected-file/HEAD/staging and new-path checks |
| `evidence-manifest.json` | Hashes of the final remediation artifacts (excluding itself) |

The full five-second one-frame performance fixture was not rerun or claimed complete. No additional dependencies, profiling optimization, implementation optimization, integration, commit or push is part of these artifacts.
