import gc
import hashlib
import io
import json
import pickle
import platform
import subprocess
import sys
import time
from contextlib import redirect_stdout
from uuid import UUID
from common import BASE,ROOT,activate,save,telemetry
mode=sys.argv[1];candidate=sys.argv[2] if mode=='capacity' else 'production';activate(candidate)
import far_local_affect_detector
from far_local_affect_detector import AudioPainDetector
if mode=='capacity':
    import runpy
    a=runpy.run_path(str(ROOT/'FAR.local-affect-detector/docs/audit/audit_harness.py'));d,r,s,c=a['setup']();n=min(10000,d.limits.max_retained_chunk_records)
    # Representation-level reclamation probe: all entries are unreferenced,
    # as after a complete reset. Not an admitted end-to-end sensor trajectory.
    d._chunks={UUID(int=i+1):(r,i*480,(i+1)*480,r.channel_ids) for i in range(n)};before=sys.getsizeof(d._chunks);d._trim();after=sys.getsizeof(d._chunks)
    save('capacity-'+candidate+'.json',dict(candidate=candidate,keys_before=n,keys_after=len(d._chunks),dict_bytes_before=before,dict_bytes_after=after,logical_chunk_charge_after=1024*len(d._chunks),source_file=far_local_affect_detector.__file__,scope='isolated private metadata retirement, not a sensor workload'));d.close()
elif mode=='native-exact':
    import native_array
    cases=[]
    for name in ('dag-1ch-10ms','dag-4ch-10ms','dag-one-frame','dag-history','dag-lagged'):
        data=pickle.loads((BASE/'dag-corpus'/(name+'.pickle')).read_bytes());events=data['events'];groups=[(e['trigger'],*(m.source_evidence for m in e['state'].mechanisms if m.status.value=='valid')) for e in events];rows=[]
        for repeat in range(3):
            for kind in (('python','numpy') if repeat%2==0 else ('numpy','python')):
                gc.collect();wall=time.perf_counter();cpu=time.process_time();values=[(AudioPainDetector._union(*g) if kind=='python' else native_array.union(*g)) for g in groups];cpu=time.process_time()-cpu;wall=time.perf_counter()-wall
                assert values==[e['aggregate'] for e in events];rows.append(dict(kind=kind,repeat=repeat,wall=wall,cpu=cpu,exact_equivalence=True))
        cases.append(dict(case=name,updates=len(events),rows=rows));save('native-exact.json',cases)
else:
    import numpy as np
    import winreg
    key=winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0');values={name:winreg.QueryValueEx(key,name)[0] for name in ('ProcessorNameString','~MHz','Identifier')}
    config=io.StringIO()
    with redirect_stdout(config):np.show_config()
    commands=[]
    for args in (['powercfg','/getactivescheme'],['C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe','-all','-products','*','-format','json']):
        try:r=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace');commands.append(dict(command=args,returncode=r.returncode,output=r.stdout+r.stderr))
        except Exception as e:commands.append(dict(command=args,error=repr(e)))
    save('system-observations.json',dict(registry=values,commands=commands,telemetry=telemetry(),numpy_configuration=config.getvalue(),unavailable=['Win32_Processor CIM query denied','Processor Information performance counter c0000bb8','No per-trial actual core residency or temperature trace'],source_context=dict(module=far_local_affect_detector.__file__,production_hash=hashlib.sha256((ROOT/'FAR.local-affect-detector/src/far_local_affect_detector/detector.py').read_bytes()).hexdigest())))
