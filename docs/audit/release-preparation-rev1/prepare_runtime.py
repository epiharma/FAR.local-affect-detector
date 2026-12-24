"""Copy current tests/fixtures with explicit installed-import guards; never edit history."""
import json,shutil,difflib,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];target=BASE/'runtime-tests';target.mkdir(exist_ok=True)
for n in ('test_clock.py','test_sensitivity.py','test_sensory.py'):shutil.copyfile(ROOT/'FAR.contracts/tests'/n,target/n)
shutil.copyfile(ROOT/'FAR.local-affect-detector/tests/test_simplified.py',target/'test_simplified.py')
shutil.copytree(ROOT/'FAR.contracts/examples',target/'examples',dirs_exist_ok=True)
adaptations=[]
for original,name in ((ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/independent/audit.py','test_independent.py'),(ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py','runtime_fixture.py')):
    text=original.read_text();lines=text.splitlines(True)
    lines=[line for line in lines if not ('sys.path[:0]=' in line or "sys.path.insert(0,str(ROOT/'FAR.clock/src'))" in line)]
    adapted=''.join(lines)
    # Guard import resolution immediately after production imports.
    needle='import far_local_affect_detector as lad\n'
    guard="assert Path(fc.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), 'contracts source leakage'\nassert Path(lad.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), 'detector source leakage'\n"
    assert needle in adapted;adapted=adapted.replace(needle,needle+guard)
    (target/name).write_text(adapted)
    adaptations.append(dict(original=str(original.relative_to(ROOT)),sha256=hashlib.sha256(original.read_bytes()).hexdigest(),copy=name,changes='Removed checkout sys.path insertions; asserted production modules under isolated sys.prefix; test/fixture bodies unchanged.',diff=''.join(difflib.unified_diff(text.splitlines(True),adapted.splitlines(True)))))
(BASE/'harness-adaptations.json').write_text(json.dumps(adaptations,indent=2))
print('Installed-only harness copies prepared')
