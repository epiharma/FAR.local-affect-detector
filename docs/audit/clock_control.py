"""Reproduce the additional original benchmark/Clock CPU control."""
import cProfile
import json
import pstats
import runpy
import sys
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[2]
b=runpy.run_path(str(root/'FAR.local-affect-detector/benchmarks/synthetic.py'))
runs=[b['run'](1,1,10) for _ in range(2)]
prof=cProfile.Profile();prof.enable();result=b['run'](1,1,10);prof.disable()
prof.dump_stats(str(here/'original-clock-mono.pstats'))
stats=pstats.Stats(prof)
summary=dict(runs=runs,profiled_result=result,trace_hook=repr(sys.gettrace()),profile_hook_after=repr(sys.getprofile()),functions=[dict(file=k[0],line=k[1],name=k[2],calls=v[1],self_seconds=v[2],cumulative_seconds=v[3]) for k,v in sorted(stats.stats.items(),key=lambda kv:kv[1][2],reverse=True)])
(here/'original-clock-control.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(runs,indent=2))
