"""Separate-process CPU/allocation/benchmark probes, with explicit source root."""
import cProfile
import json
import pstats
import runpy
import sys
import time
from pathlib import Path

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
mode,label=sys.argv[1:3]
source=BASE/'baseline-source' if label=='baseline' else ROOT/'FAR.local-affect-detector/src'
sys.path[:0]=[str(source),str(ROOT/'FAR.contracts/src'),str(ROOT/'FAR.clock/src')]
out=BASE/label;out.mkdir(exist_ok=True)
import far_local_affect_detector  # preload chosen source before runpy adds paths
import far_contracts
b=runpy.run_path(str(ROOT/'FAR.local-affect-detector/benchmarks/synthetic.py'))

if mode=='profile':
    rows=[]
    for channels in (1,4):
        p=cProfile.Profile();p.enable();r=b['run'](1,channels,10);p.disable()
        p.dump_stats(str(out/f'{channels}ch.pstats'));stats=pstats.Stats(p)
        rows.append(dict(channels=channels,result=r,total_self=stats.total_tt,functions=[dict(file=k[0],line=k[1],name=k[2],calls=v[1],self=v[2],cumulative=v[3]) for k,v in sorted(stats.stats.items(),key=lambda x:x[1][2],reverse=True)]))
    (out/'profiles.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
elif mode=='allocation':
    result=b['run'](1,1,10,False,True)
    (out/'allocation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
