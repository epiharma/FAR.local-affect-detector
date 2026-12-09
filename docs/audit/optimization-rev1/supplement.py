"""Rate coverage and fragmented-provenance profiling, outside timed trials."""
import cProfile
import json
import pstats
import runpy
import sys
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parents[3];out=base/(sys.argv[2] if len(sys.argv)>2 else 'post');out.mkdir(exist_ok=True)
sys.path[:0]=[str(root/'FAR.local-affect-detector/src'),str(root/'FAR.contracts/src'),str(root/'FAR.clock/src')]
a=runpy.run_path(str(root/'FAR.local-affect-detector/docs/audit/audit_harness.py'));a['measure'].__globals__['HERE']=out
if sys.argv[1]=='rates':
    rows=[a['measure']('positive',seconds=.2,rate=rate,block=rate//100) for rate in (8000,16000,24000)]
    (out/'rate-scaling.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
else:
    rows=[]
    for kind in ('silence','positive'):
        p=cProfile.Profile();p.enable();r=a['measure'](kind,seconds=.03,block=1);p.disable();p.dump_stats(str(out/(kind+'-one-frame.pstats')));stats=pstats.Stats(p)
        rows.append(dict(kind=kind,result=r,total_self=stats.total_tt,functions=[dict(file=k[0],line=k[1],name=k[2],calls=v[1],self=v[2],cumulative=v[3]) for k,v in sorted(stats.stats.items(),key=lambda x:x[1][2],reverse=True)]))
    (out/'one-frame-profiles.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
