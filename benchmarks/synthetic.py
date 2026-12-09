"""Synthetic timing/heap and long-exposure checks; never opens audio devices."""
import argparse
import json
import math
import platform
import sys
import time
import tracemalloc
from dataclasses import replace
from pathlib import Path
from uuid import uuid4

import numpy as np

root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/name/'src') for name in ('FAR.contracts','FAR.clock','FAR.local-affect-detector')]
from far_contracts import *
from far_clock import AgentClock, ManualTimeSource
from far_local_affect_detector import *


def process_memory():
    """Whole-process working set, including interpreter/libraries/caller PCM."""
    if sys.platform!='win32':return None
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ('peak_working_set','working_set','peak_paged_pool','paged_pool','peak_nonpaged_pool','nonpaged_pool','pagefile','peak_pagefile')]
    counters=Counters();counters.cb=ctypes.sizeof(counters)
    kernel=ctypes.WinDLL('kernel32');psapi=ctypes.WinDLL('psapi')
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(counters),counters.cb):raise ctypes.WinError()
    return dict(working_set_bytes=counters.working_set,peak_working_set_bytes=counters.peak_working_set)


def run(seconds, channels, block_ms, exposure=False, trace=False):
    rate=48000;block=int(block_ms*rate/1000);ids=tuple('ch'+str(i) for i in range(channels))
    profile=StreamingAudioPainProfile(channel_ids=ids)
    if exposure:profile=replace(profile,frequency=replace(profile.frequency,knots_hz_gain_db=((100.,0.),(22000.,0.))))
    source=ManualTimeSource();clock=AgentClock(source);clock.start()
    reg=AudioRegistration('synthetic','session','epoch','adc',rate,ids);sensor=uuid4()
    detector=AudioPainDetector(sensor_id=sensor,detector_id=uuid4(),clock=clock.view,profile=profile);detector.start()
    times=[];states=refs=peak_chunks=peak_spans=0;positive_frame=None;max_error=0.;last_e=0.
    if trace:tracemalloc.start()
    start=time.perf_counter()
    for frame in range(0,int(seconds*rate),block):
        n=min(block,int(seconds*rate)-frame);t=np.arange(frame,frame+n)/rate
        x=np.sqrt(2)*10**(-27/20)*np.sin(2*np.pi*1000*t) if exposure else np.zeros(n)
        if exposure:x[t>=30]=0
        audio=InterleavedAudio(ids,np.repeat(x.astype(np.float32)[:,None],channels,axis=1).tobytes())
        chunk=SensoryChunk(uuid4(),sensor,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(reg,frame,frame+n,audio))
        before=time.perf_counter();out=detector.process(chunk);times.append(time.perf_counter()-before)
        states+=len(out.states);refs+=sum(len(s.source_evidence)+sum(len(v.source_evidence) for v in s.mechanisms) for s in out.states)
        peak_chunks=max(peak_chunks,len(detector._chunks));peak_spans=max(peak_spans,sum(len(l.lineage) for l in detector._lanes.values()))
        if exposure:
            for state in out.states:
                if positive_frame is None and state.known_intensity_lower_bound>0:positive_frame=state.context.frontier_frame
            last_e=detector._lanes['ch0'].exposure
            elapsed=detector._lanes['ch0'].exposure_end/rate;load=(18/35)**1.1
            expected=3.5*load*(-math.expm1(-min(elapsed,30)/35))*math.exp(-max(0,elapsed-30)/35)
            max_error=max(max_error,abs(last_e-expected))
        del out
    wall=time.perf_counter()-start;heap=tracemalloc.get_traced_memory() if trace else None
    if trace:tracemalloc.stop()
    detector.close();assert detector.state is DetectorState.CLOSED
    result=dict(seconds=seconds,channels=channels,block_ms=block_ms,traced=trace,process_ms_percentiles=dict(zip(('p50','p95','p99'),[float(v) for v in np.percentile(times,[50,95,99])*1000])),wall_seconds=wall,states=states,span_references=refs,peak_retained_chunks=peak_chunks,peak_exposure_spans=peak_spans,traced_current_peak_bytes=heap,process_memory=process_memory(),last_borrowed_pcm_bytes=len(audio.samples),retained_ndarray_bytes=0)
    if exposure:
        load=(18/35)**1.1;crossing=-35*math.log(1-.75/(3.5*load));expected_first=(math.floor(crossing/.004)+1)*192
        assert positive_frame==expected_first,(positive_frame,expected_first)
        assert max_error<1e-7,max_error
        result.update(first_positive_frame=positive_frame,expected_first_positive_frame=expected_first,max_ode_absolute_error=max_error,last_exposure=last_e)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--exposure',action='store_true');parser.add_argument('--seconds',type=float,default=1);parser.add_argument('--channels',type=int,default=1);parser.add_argument('--block-ms',type=float,default=10);parser.add_argument('--trace',action='store_true')
    args=parser.parse_args();print(json.dumps(dict(host=platform.platform(),processor=platform.processor(),python=sys.version,numpy=np.__version__,result=run(args.seconds,args.channels,args.block_ms,args.exposure,args.trace)),indent=2))
