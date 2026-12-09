"""Final source gets the added permanent retirement regression, then all probes."""
import json
import subprocess
import sys
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parents[3];label='final03b';out=base/label;out.mkdir(exist_ok=True)
cmd=[sys.executable,'-B',str(root/'FAR.local-affect-detector/tests/run_tests.py')]
with (out/'regression-final.log').open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
(out/'regression-final-command.json').write_text(json.dumps(dict(command=cmd,returncode=r.returncode),indent=2),encoding='utf-8')
print('final regression',r.returncode,flush=True)
if r.returncode:raise SystemExit(1)
for script in ('final_runner.py','post_runner.py'):
    r=subprocess.run([sys.executable,'-B',str(base/script),label])
    if r.returncode:raise SystemExit(1)
