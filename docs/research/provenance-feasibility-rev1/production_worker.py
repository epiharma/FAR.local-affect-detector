import ast
import cProfile
import gc
import hashlib
import json
import pstats
import runpy
import sys
import time
from pathlib import Path
from uuid import UUID
from unittest.mock import patch
import numpy as np
from common import BASE,ROOT,activate,save,telemetry
mode,candidate,tag=sys.argv[1:4];activate(candidate)
import far_contracts
import far_local_affect_detector
from far_local_affect_detector import *
from far_contracts import *
import far_local_affect_detector.detector as implementation
out=BASE/'runs'/tag;out.mkdir(parents=True,exist_ok=True)
b=runpy.run_path(str(ROOT/'FAR.local-affect-detector/benchmarks/synthetic.py'))
a=runpy.run_path(str(ROOT/'FAR.local-affect-detector/docs/audit/audit_harness.py'));a['measure'].__globals__['HERE']=out

if mode=='regression':
    runpy.run_path(str(ROOT/'FAR.local-affect-detector/tests/run_tests.py'),run_name='__main__')
elif mode=='independent':a['correctness']()
elif mode=='equivalence':
    text=(ROOT/'FAR.local-affect-detector/docs/audit/optimization-rev1/verify.py').read_text();tree=ast.parse(text)
    nodes=[v for v in tree.body if isinstance(v,(ast.ClassDef,ast.FunctionDef)) and v.name in ('CounterClock','equivalence')]
    ns=dict(globals(),HERE=out,STAGE='current',save=lambda name,data:save(Path('runs')/tag/name,data));exec(compile(ast.Module(body=nodes,type_ignores=[]),'unchanged-equivalence-fixtures','exec'),ns);ns['equivalence']()
elif mode=='bench':
    channels=int(sys.argv[4]);condition=sys.argv[5] if len(sys.argv)>5 else 'fresh-warm';repeats=3 if condition in ('long-lived','gc-off','gc-on') else 1
    if condition!='cold':b['run'](.1,1,10)
    rows=[]
    for repeat in range(repeats):
        if condition=='gc-off':gc.disable()
        else:gc.enable()
        before=telemetry();gc_before=gc.get_stats();cpu=time.process_time();r=b['run'](1,channels,10);cpu=time.process_time()-cpu;after=telemetry()
        r.update(candidate=candidate,condition=condition,repeat=repeat,cpu_seconds=cpu,rtf=1/r['wall_seconds'],gc_before=gc_before,gc_after=gc.get_stats(),telemetry_before=before,telemetry_after=after)
        rows.append(r);save(Path('runs')/tag/'bench.json',rows)
    gc.enable()
elif mode=='fragmented':
    a['measure']('silence',seconds=.1,block=480);r=a['measure']('positive',seconds=.03,block=1);r.update(candidate=candidate);save(Path('runs')/tag/'fragmented.json',r)
elif mode=='delivery':a['latency']()
elif mode in ('profile','profile-process'):
    channels=int(sys.argv[4]);prof=cProfile.Profile(time.process_time_ns,1e-9) if mode=='profile-process' else cProfile.Profile();b['run'](.1,1,10)
    if mode=='profile-process':
        original=AudioPainDetector.process
        def observed(self,chunk):
            prof.enable()
            try:return original(self,chunk)
            finally:prof.disable()
        with patch.object(AudioPainDetector,'process',observed):r=b['run'](1,channels,10)
    else:prof.enable();r=b['run'](1,channels,10);prof.disable()
    prof.dump_stats(str(out/'profile.pstats'))
    classes={}
    for module in (far_contracts,sys.modules['far_contracts.sensory'],sys.modules['far_local_affect_detector.contracts']):
        for obj in vars(module).values():
            if isinstance(obj,type):
                for name in ('__init__','__post_init__','__hash__','__eq__'):
                    fn=getattr(obj,name,None)
                    if hasattr(fn,'__code__'):classes[fn.__code__]=obj.__name__+'.'+name
    entries=[]
    for entry in prof.getstats():
        code=entry.code
        entries.append(dict(file=getattr(code,'co_filename','~'),line=getattr(code,'co_firstlineno',0),name=classes.get(code,getattr(code,'co_qualname',str(code))),calls=entry.callcount,self=entry.inlinetime,cumulative=entry.totaltime))
    save(Path('runs')/tag/'profile.json',dict(candidate=candidate,channels=channels,timer='process_time_ns' if mode=='profile-process' else 'default elapsed',scope='process-only' if mode=='profile-process' else 'whole-benchmark',module_file=far_local_affect_detector.__file__,result=r,total_self=sum(v['self'] for v in entries),entries=sorted(entries,key=lambda x:x['self'],reverse=True),edges=[dict(caller=classes.get(entry.code,getattr(entry.code,'co_qualname',str(entry.code))),callee=classes.get(child.code,getattr(child.code,'co_qualname',str(child.code))),calls=child.callcount,cumulative=child.totaltime) for entry in prof.getstats() for child in (entry.calls or [])]))
elif mode=='allocation':
    r=b['run'](1,int(sys.argv[4]),10,False,True);save(Path('runs')/tag/'allocation.json',r)
else:raise ValueError(mode)
