"""Independent endpoint/feature/aggregate oracles; no production DSP helpers."""
import math
from dataclasses import replace
from unittest.mock import patch

import numpy as np
from far_contracts import *
from far_local_affect_detector import *
from test_detector import Harness


def response(x, p):
    return min(1., max(0., (x-p.onset)/(p.saturation-p.onset)))**p.exponent


def reference_value(m, spec, x, rate, previous, exposure):
    rms=math.sqrt(sum(float(v)**2 for v in x)/len(x))
    level=20*math.log10(max(rms,1e-12))
    if m is MechanismId.LEVEL:
        return response(level,spec.response_dbfs),exposure
    if m is MechanismId.TRANSIENT:
        peak=max(abs(float(v)) for v in x)
        crest=20*math.log10(max(peak,1e-12)/max(rms,1e-12))
        z=response(crest,spec.crest_response_db)
        if previous is not None:
            old_level,dt=previous
            z=max(z,response(max(0,(level-old_level)/dt),spec.rise_response_db_per_s))
        return response(z*response(peak,spec.peak_gate_amplitude),spec.transformed_response),exposure
    if m is MechanismId.EXPOSURE:
        decay=math.exp(-len(x)/rate/spec.recovery_seconds)
        e=exposure*decay+spec.accumulation_per_second*spec.recovery_seconds*response(level,spec.load_response_dbfs)*(1-decay)
        return response(e,spec.exposure_response),e
    n=len(x);k=2**math.ceil(math.log2(n))
    w=np.array([.5-.5*math.cos(2*math.pi*j/n) for j in range(n)])
    transform=np.fft.rfft(x*w,k)
    bins=np.arange(k//2+1)*rate/k
    power=np.array([(1 if j in (0,k//2) else 2)*abs(z)**2/(k*sum(w*w)) for j,z in enumerate(transform)])
    mask=(bins>=spec.analysis_min_hz)&(bins<=min(spec.analysis_max_hz,rate/2))
    f,q=bins[mask],power[mask];total=sum(q)
    if m is MechanismId.FREQUENCY:
        knots=np.array(spec.knots_hz_gain_db)
        gains=np.interp(np.log2(f),np.log2(knots[:,0]),knots[:,1])
        excess=sum((10**(g/10)-1)*v for g,v in zip(gains,q))
        return response(10*math.log10(max(excess,1e-24)),spec.excess_power_response_dbfs)*response(level,spec.level_gate_dbfs),exposure
    if m is MechanismId.CONCENTRATION:
        t=0.
        if total>1e-24:
            lo,hi=spec.analysis_min_hz,min(spec.analysis_max_hz,rate/2)
            for center in f:
                c=sum(q[(f>=center-spec.neighborhood_half_width_hz)&(f<=center+spec.neighborhood_half_width_hz)])/total
                b=(min(hi,center+spec.neighborhood_half_width_hz)-max(lo,center-spec.neighborhood_half_width_hz))/(hi-lo)
                t=max(t,min(1,max(0,(c-b)/(1-b))))
        return response(t*response(level,spec.level_gate_dbfs),spec.concentration_response),exposure
    h=0. if total<=1e-24 else sum(v*min(1,max(0,(hz-spec.ramp_low_hz)/(spec.ramp_high_hz-spec.ramp_low_hz))) for hz,v in zip(f,q))/total
    return response(h*response(level,spec.level_gate_dbfs),spec.response),exposure


class NumericalTests(Harness):
    def test_independent_schedule_features_and_aggregate(self):
        p=StreamingAudioPainProfile();rate=48000;t=np.arange(4800)/rate
        x=(.12*np.sin(2*np.pi*1000*t)+.18*np.sin(2*np.pi*6000*t)).astype(np.float32)
        x[2000:2024]=.85
        states=self.detector(profile=p).process(self.chunk(x)).states
        work=[]
        for i,m in enumerate(MechanismId):
            spec=getattr(p,m.value);n=(spec.schedule.window_ns*rate+500000000)//1000000000;j=0
            while n+j*spec.schedule.hop_ns*rate//1000000000<=len(x):
                end=n+j*spec.schedule.hop_ns*rate//1000000000
                work.append((end,i,m,j,n));j+=1
        work.sort();self.assertEqual(len(states),len(work))
        known={};old_level=None;old_end=None;exposure=0
        for state,(end,_,m,j,n) in zip(states,work):
            spec=getattr(p,m.value)
            previous=None if old_level is None else (old_level,(end-old_end)/rate)
            value,exposure=reference_value(m,spec,x[end-n:end],rate,previous,exposure)
            if m is MechanismId.TRANSIENT:
                old_level=20*math.log10(max(float(np.sqrt(np.mean(x[end-n:end].astype(float)**2))),1e-12));old_end=end
            until=n+(j+1)*spec.schedule.hop_ns*rate//1000000000
            known[m]=(value,until)
            known={key:v for key,v in known.items() if v[1]>end}
            self.assertEqual(state.context.frontier_frame,end)
            record=next(v for v in state.mechanisms if v.mechanism is m)
            self.assertAlmostEqual(record.value,value,delta=1e-9)
            lower=1-math.prod(1-v[0] for v in known.values())
            self.assertAlmostEqual(state.known_intensity_lower_bound,lower,delta=1e-9)
            self.assertEqual(state.assessment is AssessmentStatus.COMPLETE,len(known)==6)
            self.assertEqual({s.chunk_id for s in state.source_evidence},set(state.chunk_ids))

    def test_fractional_rate_exposure_has_no_holes_or_overlap(self):
        reg=replace(self.reg,sample_rate_hz=44100);d=self.detector()
        states=d.process(self.chunk(np.full(4410,.2),reg=reg)).states
        # Exact nonoverlapping coverage and analytic constant-load duration.
        exposure_records=[];seen=set()
        for state in states:
            v=next(v for v in state.mechanisms if v.mechanism is MechanismId.EXPOSURE)
            if v.status is ContributionStatus.VALID and id(v) not in seen:
                exposure_records.append(v);seen.add(id(v))
        self.assertEqual(len(exposure_records),25)
        self.assertEqual(exposure_records[-1].source_evidence[0].start_frame,0)
        self.assertEqual(exposure_records[-1].source_evidence[-1].stop_frame,4409)
        actual=d._lanes['ch0'].exposure
        load=response(20*math.log10(float(np.float32(.2))),d.profile.exposure.load_response_dbfs)
        self.assertAlmostEqual(actual,.1*35*load*(-math.expm1(-(4409/44100)/35)),delta=1e-12)
        d.close()
        # Closing integrates the remaining actual single frame, exactly once.

    def test_cadence_changes_are_independent(self):
        p=StreamingAudioPainProfile();p2=replace(p,concentration=replace(p.concentration,schedule=MechanismSchedule(60000000,15000000)))
        def endpoints(profile):
            out=self.detector(profile=profile).process(self.chunk(np.zeros(4800))).states
            found={m:[] for m in MechanismId};last={}
            for s in out:
                for v in s.mechanisms:
                    if v.status is ContributionStatus.VALID and last.get(v.mechanism) is not v:
                        found[v.mechanism].append((s.context.frontier_frame,v.value));last[v.mechanism]=v
            return found
        a,b=endpoints(p),endpoints(p2)
        self.assertNotEqual(a[MechanismId.CONCENTRATION],b[MechanismId.CONCENTRATION])
        for m in MechanismId:
            if m is not MechanismId.CONCENTRATION:self.assertEqual(a[m],b[m])

    def test_timestamps_are_captured_before_snapshot_allocation(self):
        import far_local_affect_detector.detector as implementation
        d=self.detector();original=implementation.LocalPainState
        def allocate(*args,**kwargs):
            self.source.advance(10)
            return original(*args,**kwargs)
        with patch.object(implementation,'LocalPainState',side_effect=allocate):
            states=d.process(self.chunk(np.full(480,.9))).states
        self.assertEqual(states[0].evaluated_at,0)
        self.assertEqual(states[-1].evaluated_at,10*(len(states)-1))
        self.assertTrue(all(s.detected_at==s.evaluated_at for s in states if s.known_intensity_lower_bound>0))

    def test_expired_lagged_channel_is_not_made_current(self):
        reg=replace(self.reg,channel_ids=('ch0','ch1'));p=StreamingAudioPainProfile(channel_ids=reg.channel_ids)
        d=self.detector(profile=p)
        one=replace(reg,channel_ids=('ch0','ch1'))
        def subset(channel,start,size,value):
            return SensoryChunk(self.chunk(np.zeros(1)).id,self.sensor,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(one,start,start+size,InterleavedAudio((channel,),np.full(size,value,dtype=np.float32).tobytes())))
        d.process(subset('ch0',0,4801,0))
        out=d.process(subset('ch1',0,481,.9)).states
        self.assertTrue(out);self.assertTrue(all(s.context.frontier_frame==4800 for s in out))
        self.assertTrue(all(s.known_intensity_lower_bound==0 for s in out))
        self.assertTrue(all(s.intensity is None for s in out))
        with patch.object(d,'_evaluate',wraps=d._evaluate) as evaluate:d.close()
        endpoints=[call.args[3] for call in evaluate.call_args_list]
        self.assertEqual(endpoints,[481,4801])

    def test_common_band_across_supported_rates(self):
        results=[]
        for rate in (8000,16000,24000,44100,48000,96000):
            reg=replace(self.reg,sample_rate_hz=rate);t=np.arange(round(.12*rate))/rate
            states=self.detector().process(self.chunk(np.sqrt(2)*10**(-14/20)*np.sin(2*np.pi*1000*t),reg=reg)).states
            values={}
            for state in states:
                for v in state.mechanisms:
                    if v.status is ContributionStatus.VALID:values[v.mechanism]=v.value
            results.append(values)
        for values in results:
            for m in MechanismId:self.assertAlmostEqual(values[m],results[-1][m],delta=.04)

    def test_independent_spectral_fixture_relationships(self):
        def features(x):
            out=self.detector().process(self.chunk(x)).states;values={}
            for state in out:
                for v in state.mechanisms:
                    if v.status is ContributionStatus.VALID:values[v.mechanism]=v.value
            return values
        t=np.arange(4800)/48000
        def tone(hz,db):return np.sqrt(2)*10**(db/20)*np.sin(2*np.pi*hz*t)
        low=features(tone(700,-19));high=features(tone(6000,-19))
        self.assertGreater(high[MechanismId.FREQUENCY],low[MechanismId.FREQUENCY]+.1)
        narrow=features(tone(1000,-14));sharp=features(tone(8000,-14))
        self.assertGreater(sharp[MechanismId.SHARPNESS],narrow[MechanismId.SHARPNESS]+.1)
        j=np.arange(101);broad=np.sin(2*np.pi*(100+31*j[None,:])*t[:,None]+2*np.pi*j[None,:]**2/101).sum(axis=1)
        broad*=10**(-14/20)/np.sqrt(np.mean(broad*broad));self.assertLessEqual(max(abs(broad)),1)
        spread=features(broad);self.assertGreater(narrow[MechanismId.CONCENTRATION],spread[MechanismId.CONCENTRATION]+.1)
        self.assertTrue(all(v==0 for v in features(tone(6000,-70)).values()))

    def test_parseval_normalization_with_fft_extension(self):
        from far_local_affect_detector._spectral import spectrum
        for n in (117,128,231):
            x=np.sin(np.arange(n)*.37);w=.5-.5*np.cos(2*np.pi*np.arange(n)/n)
            _,q=spectrum(x,48000,0,24000)
            self.assertAlmostEqual(float(sum(q)),float(sum((w*x)**2)/sum(w*w)),delta=1e-12)

    def test_one_frame_and_seeded_irregular_partition(self):
        x=np.sin(np.arange(4800)*2*np.pi*1000/48000)*10**(-70/20)
        def run(sizes):
            d=self.detector();out=[];start=0
            for size in sizes:
                z=x[start:start+size]
                if not len(z):break
                out.extend(d.process(self.chunk(z,start)).states);start+=len(z)
            self.assertEqual(start,len(x))
            return [(s.context.frontier_frame,s.intensity,s.known_intensity_lower_bound,s.assessment) for s in out]
        expected=run([4800]);self.assertEqual(run([1]*4800),expected)
        rng=np.random.default_rng(9);self.assertEqual(run(rng.integers(1,1001,100)),expected)

