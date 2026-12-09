"""Representative owned-graph shallow-size check against final logical fees.

This checks live reachable Python objects, not native scratch/RSS/allocator
fragmentation; the production formula separately reserves scratch and headers.
"""
import dataclasses
import json
import runpy
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ns=runpy.run_path(str(HERE/'audit.py'))
fc,lad=ns['fc'],ns['lad']

def owned_size(roots):
    stack=list(roots);seen=set();total=0
    while stack:
        value=stack.pop()
        if id(value) in seen:continue
        seen.add(id(value));total+=sys.getsizeof(value)
        if type(value) is dict:stack.extend(value.keys());stack.extend(value.values())
        elif type(value) in (tuple,list):stack.extend(value)
        elif dataclasses.is_dataclass(value):stack.extend(getattr(value,f.name) for f in dataclasses.fields(value))
        elif type(value) is ns['UUID']:stack.append(value.int)
    return total

rows=[]
for channels,bits,coordinate in ((1,128,0),(4,128,0),(1,128,2**120),(4,2048,2**1024)):
    limits=lad.AudioPainResourceLimits(max_integer_bits=bits)
    d,r,s,clock=ns['setup'](channels,limits)
    r=dataclasses.replace(r,source_id='漢'*64)
    output=d.process(ns['chunk'](r,s,coordinate,480,.2))
    observed={}
    original=d._resource
    def observe(condition,message):
        if message=='logical state capacity':observed['logical_bytes']=sys._getframe(1).f_locals['size']
        return original(condition,message)
    d._resource=observe
    d._check_limits(output.signals)
    del d._resource
    # Clock, intrinsic configuration and caller PCM are externally owned and
    # deliberately excluded. Current source metadata and output closure count.
    roots=[d._lanes,d._values,d._registration,d._frontier,d._last_time,output]
    measured=owned_size(roots)
    rows.append(dict(channels=channels,max_integer_bits=bits,coordinate_bits=coordinate.bit_length(),registration_unicode_utf8_bytes=192,logical_bytes=observed['logical_bytes'],measured_shallow_reachable_bytes=measured,logical_exceeds_measured=observed['logical_bytes']>=measured,outputs=len(output.signals)))
    assert rows[-1]['logical_exceeds_measured'],rows[-1]
    d.close()
(HERE/'resource-probe.json').write_text(json.dumps(dict(passed=True,rows=rows,scope='Reachable current lanes/contributions/registration/frontier/Clock scalar and returned batch including UUID integer values, once per identity. Excludes externally owned Clock/configuration/PCM, runtime type internals and transient native scratch. Not universal allocator/RSS proof.'),indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
