"""Synthetic public API only, with installed modules and deterministic Clock."""
import sys,json,hashlib,dataclasses
from pathlib import Path
from uuid import uuid4
import numpy as np
import far_contracts as fc
from far_local_affect_detector import AudioPainDetector,StreamingAudioPainProfile
import far_local_affect_detector as lad
assert all(Path(m.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()) for m in (fc,lad,np))
class Clock:
    timeline_id=uuid4()
    def __init__(self):self.t=0
    def now(self):self.t+=1;return self.t
sensor=uuid4();detector=uuid4();clock=Clock();r=fc.AudioRegistration('installed','session','epoch','adc',48000,('a','b'))
interval=fc.EvidenceInterval(fc.TemporalStatus.UNSYNCHRONIZED,None,None,None)
d=AudioPainDetector(sensor_id=sensor,detector_id=detector,clock=clock,profile=StreamingAudioPainProfile(channel_ids=r.channel_ids))
assert not d.start().signals
def chunk(reg,a,n,channels,value):return fc.SensoryChunk(uuid4(),sensor,interval,fc.AudioPayload(reg,a,a+n,fc.InterleavedAudio(channels,np.full((n,len(channels)),value,dtype=np.float32).tobytes())))
def gap(a,b=None):
    details=fc.AudioDiscontinuityDetails(r,('a',),gap_anchor_frame=a) if b is None else fc.AudioDiscontinuityDetails(r,('a',),a,b)
    return fc.SensorDiscontinuity(uuid4(),sensor,clock.now(),interval,fc.DiscontinuityReason.MISSING_DATA,details)
zero=d.process(chunk(r,0,4800,('a',),0.)).signals;assert zero and all(s.intensity==0 for s in zero)
d.notify_discontinuity(gap(4800))
unknown=d.process(chunk(r,0,480,('b',),0.)).signals;assert unknown and all(s.intensity is None for s in unknown)
positive=d.process(chunk(r,4800,480,('a',),.8)).signals;assert any(s.intensity is not None and s.intensity>0 for s in positive)
d.notify_discontinuity(gap(5280,5328));d.process(chunk(r,5328,480,('a',),0.))
new=dataclasses.replace(r,epoch_id='next')
d.notify_discontinuity(fc.SensorDiscontinuity(uuid4(),sensor,clock.now(),interval,fc.DiscontinuityReason.SOURCE_RESTART,fc.AudioDiscontinuityDetails(r,r.channel_ids,next_registration=new)))
d.process(chunk(new,0,480,new.channel_ids,0.));d.close();assert not d.close().signals
assert d.sensor_id==sensor and d.detector_id==detector and d.clock is clock
assert all(type(s) is fc.LocalPainState and type(s.detected_at) is int for s in (*zero,*unknown,*positive))
Path(sys.argv[1]).write_text(json.dumps(dict(passed=True,zero_states=len(zero),none_states=len(unknown),positive_states=len(positive),clock='contract-compliant deterministic Clock; no extra FAR implementation dependency',import_paths={m.__name__:m.__file__ for m in (fc,lad,np)}),indent=2))
print('Public API installed smoke PASS')
