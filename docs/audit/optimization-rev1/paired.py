"""Fresh-process alternating measurements using the original benchmark."""
import json
import os
import runpy
import subprocess
import sys
import time
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parents[3];out=base/os.environ.get('FAR_OPT_COMPARISON','paired');out.mkdir(exist_ok=True)
if len(sys.argv)>1:
    label,ch,repeat=sys.argv[1:];ch=int(ch)
    snapshot=base/(label+'-source')
    sys.path[:0]=[str(snapshot) if snapshot.is_dir() else str(root/'FAR.local-affect-detector/src'),str(root/'FAR.contracts/src'),str(root/'FAR.clock/src')]
    import far_contracts,far_local_affect_detector
    original=root/'FAR.local-affect-detector/benchmarks/synthetic.py'
    text=original.read_text().replace("('p50','p95','p99')","('p50','p95','p99','max')").replace('np.percentile(times,[50,95,99])','np.percentile(times,[50,95,99,100])')
    b=dict(__name__='paired_benchmark',__file__=str(original));exec(compile(text,str(original),'exec'),b);b['run'](.1,1,10)
    cpu=time.process_time();r=b['run'](1,ch,10);r.update(label=label,repeat=int(repeat),cpu_seconds=time.process_time()-cpu,rtf=1/r['wall_seconds'])
    (out/f'{label}-{ch}ch-{repeat}.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
else:
    commands=[]
    for repeat in range(3):
        for ch in (1,4):
            for label in (('baseline','final') if repeat%2==0 else ('final','baseline')):
                cmd=[sys.executable,'-B',str(Path(__file__)),label,str(ch),str(repeat)];r=subprocess.run(cmd,capture_output=True,text=True)
                commands.append(dict(command=cmd,returncode=r.returncode,output=r.stdout+r.stderr));(out/'commands.json').write_text(json.dumps(commands,indent=2),encoding='utf-8');print(label,ch,repeat,r.returncode,flush=True)
                if r.returncode:raise SystemExit(1)
