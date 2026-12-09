"""Research-only setup, telemetry and immutable evidence utilities."""
import ctypes
import json
import os
import sys
import time
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def activate(candidate='production'):
    local=BASE/'candidate-a' if candidate=='a' else ROOT/'FAR.local-affect-detector/src'
    sys.path[:0]=[str(local),str(ROOT/'FAR.contracts/src'),str(ROOT/'FAR.clock/src')]
def save(path,value):
    p=BASE/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,indent=2,default=str),encoding='utf-8')
def telemetry():
    result=dict(perf_counter=time.perf_counter(),process_time=time.process_time(),logical_cpus=os.cpu_count())
    if sys.platform!='win32':return result
    try:
        from ctypes import wintypes as w
        k=ctypes.WinDLL('kernel32');k.GetCurrentProcess.restype=w.HANDLE
        process=k.GetCurrentProcess();mask=ctypes.c_size_t();system=ctypes.c_size_t()
        k.GetProcessAffinityMask.argtypes=[w.HANDLE,ctypes.POINTER(ctypes.c_size_t),ctypes.POINTER(ctypes.c_size_t)]
        if k.GetProcessAffinityMask(process,ctypes.byref(mask),ctypes.byref(system)):result['affinity_mask']=mask.value
        class FileTime(ctypes.Structure):_fields_=[('low',w.DWORD),('high',w.DWORD)]
        idle,kernel,user=FileTime(),FileTime(),FileTime()
        if k.GetSystemTimes(ctypes.byref(idle),ctypes.byref(kernel),ctypes.byref(user)):
            result['system_times_100ns']={name:(v.high<<32)|v.low for name,v in (('idle',idle),('kernel',kernel),('user',user))}
        class Power(ctypes.Structure):_fields_=[(s,w.ULONG) for s in ('number','max_mhz','current_mhz','limit_mhz','max_idle','current_idle')]
        arr=(Power*(os.cpu_count() or 1))();p=ctypes.WinDLL('powrprof');rc=p.CallNtPowerInformation(11,None,0,ctypes.byref(arr),ctypes.sizeof(arr))
        result['power_query_status']=rc
        if rc==0:result['reported_processor_power']=[{name:getattr(row,name) for name,_ in Power._fields_} for row in arr]
    except Exception as e:result['telemetry_error']=repr(e)
    return result
