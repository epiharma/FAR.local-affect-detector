"""Deterministic generated-audio verification of the restricted native criterion."""
import math
import unittest
from dataclasses import FrozenInstanceError, replace
from uuid import UUID, uuid4

import numpy as np
from far_contracts import (
    AcquisitionQuality, AudioDiscontinuityDetails, AudioPayload, AudioRegistration,
    DetectorConfigurationError, DetectorInputError, DetectorLifecycleError, DetectorResourceError,
    DetectorState, DiscontinuityReason, EvidenceInterval, InterleavedAudio, LocalBlissState,
    PlanarAudio, SensoryChunk, SensorDiscontinuity, TemporalStatus,
)
from far_local_affect_detector import (
    AudioBlissDetector, HarmonicCoherenceProfile, AudioBlissResourceLimits,
    AudioPainDetector, StreamingAudioPainProfile,
)
from far_local_affect_detector.bliss import _HarmonicEvaluator, bliss_assessment_id


N = 3840
RATE = 48000


class CounterClock:
    timeline_id = UUID(int=1)

    def __init__(self): self.t = 10**12

    def now(self):
        self.t += 1
        return self.t


def tones(freqs, amps=None, *, frames=N, offset=0, phase=0.):
    t = (np.arange(offset, offset+frames))/RATE
    amps = (.10,)*len(freqs) if amps is None else amps
    return sum(a*np.sin(2*np.pi*f*t+phase) for f,a in zip(freqs, amps)).astype(np.float32)


def harmonics(f=430, a=.10, n=4, **kwargs):
    return tones(tuple(f*i for i in range(1,n+1)), (a,)*n, **kwargs)


def interval(a,b,offset=0):
    return EvidenceInterval(TemporalStatus.SYNCHRONIZED,
                            offset+a*10**9//RATE,offset+b*10**9//RATE,0)


class BlissTests(unittest.TestCase):
    def setUp(self):
        self.clock=CounterClock()
        self.sensor=uuid4()
        self.detector=uuid4()
        self.reg=AudioRegistration('generated','case','epoch','adc',RATE,('mono',))
        self.profile=HarmonicCoherenceProfile('generated','mono')
        self.d=self.new_detector()

    def new_detector(self, **kwargs):
        d=AudioBlissDetector(sensor_id=self.sensor,detector_id=self.detector,
                            clock=self.clock,profile=self.profile,**kwargs)
        self.assertEqual(d.start().signals, ())
        return d

    def chunk(self, a, x, *, timing=None, reg=None, quality=None, planar=False, identity=None):
        audio=PlanarAudio(('mono',),(x.tobytes(),)) if planar else InterleavedAudio(('mono',),x.tobytes())
        return SensoryChunk(identity or uuid4(),self.sensor,timing or interval(a,a+len(x)),
                            AudioPayload(reg or self.reg,a,a+len(x),audio,quality=quality))

    def assessment(self, a, x, **kwargs):
        return self.d.process(self.chunk(a,x,**kwargs)).signals

    def assertNoPositive(self, x):
        self.assertEqual(self.d._evaluator.evaluate(x).intensity,0.)

    def test_numeric_independent_explicit_tube_oracle(self):
        x=harmonics(455,n=5,a=.07,phase=.3)
        measurement=self.d._evaluator.evaluate(x)
        self.assertGreater(measurement.intensity,0.)
        # Independent explicit physical tube union and normalized common energy.
        # A different (unvectorized) calculation, no private grid/prefix reuse.
        y=np.asarray(x,dtype=float)
        w=np.array([.5-.5*math.cos(2*math.pi*j/N) for j in range(N)])
        window=(y-math.fsum(y)/N)*w
        bins=tuple(k for k in range(2049) if 80 <= k*RATE/4096 <= 6000)
        E=np.abs(np.fft.rfft(window,4096))**2
        total=math.fsum(float(E[k]) for k in bins)
        # Explicit DFT on independent selected bin coefficients.
        for k in (38,39,40,77,117):
            re=math.fsum(float(v)*math.cos(2*math.pi*k*j/4096) for j,v in enumerate(window))
            im=math.fsum(-float(v)*math.sin(2*math.pi*k*j/4096) for j,v in enumerate(window))
            self.assertTrue(math.isclose(float(E[k]),re*re+im*im,rel_tol=1e-10,abs_tol=1e-10))
        for c in measurement.candidates:
            tubes=[tuple(k for k in bins if abs(k*RATE/4096-h*c.fundamental) <= max(2*RATE/N,.01*h*c.fundamental))
                   for h in range(1,13) if h*c.fundamental<=6000]
            union=set().union(*map(set,tubes))
            self.assertEqual(sum(map(len,tubes)),len(union))
            H=math.fsum(float(E[k]) for k in union)/total
            v=len(union)/len(bins)
            expected=max(0.,min(1.,(H-v)/(1-v)))
            self.assertAlmostEqual(c.harmonic_energy_fraction,H,places=12)
            self.assertAlmostEqual(c.bandwidth_fraction,v,places=12)
            self.assertAlmostEqual(c.coherence,expected,places=12)
            self.assertEqual(c.indices[0],1)
            self.assertGreaterEqual(len(c.indices)-1,3)
            self.assertEqual(math.gcd(*c.indices),1)
            for h in c.indices:
                self.assertGreaterEqual(math.fsum(float(E[k]) for k in tubes[h-1])/total,.02)
        self.assertAlmostEqual(measurement.intensity,max(0.,min(1.,(measurement.coherence-.35)/.45)))

    def test_silence_pure_sinusoid_insufficient_overtones_and_cessation(self):
        for name,x in [('silence',np.zeros(N,dtype=np.float32)),('pure',tones((430,))),
                       ('two_overtones',harmonics(430,n=3))]:
            with self.subTest(name=name): self.assertNoPositive(x)
        self.assertEqual([s.intensity for s in self.assessment(0,harmonics())],[None])
        self.assertGreater(self.assessment(N,harmonics(offset=N))[0].intensity,0)
        self.assertEqual(self.assessment(2*N,np.zeros(N,dtype=np.float32))[0].intensity,0)
        self.assertEqual(self.assessment(3*N,tones((430,)))[0].intensity,0)

    def test_unobserved_fundamental_aliased_gcd_unresolved_and_inharmonic(self):
        cases=(('missing_fundamental',tones((900,1350,1800,2250))),
               ('aliased_even_indices',tones((1200,2400,3600,4800))),
               ('unresolved',tones((400,410,420,430))),
               ('inharmonic',tones((293,701,1111,1973))),
               ('broad_noise',np.random.default_rng(998).uniform(-.3,.3,N).astype(np.float32)))
        for name,x in cases:
            with self.subTest(name=name): self.assertNoPositive(x)

    def test_inharmonic_exact_approximate_tube_boundary(self):
        # Attempt-01 expected exact inharmonicity to always be negative.
        # The approved finite-width tubes do not impose exact integer ratios.
        # This actual signal has no exact common 245Hz f0 but its observed
        # peaks satisfy finite-resolution approximate indices (1,3,5,8).
        # Require the independent explicit formula and lower coherence than a
        # resolved exact harmonic control, not an unauthorized extra rejection.
        frequencies=(273,710,1237,1983)
        x=tones(frequencies)
        result=self.d._evaluator.evaluate(x)
        c=result.candidates[0]
        self.assertEqual((c.fundamental,c.indices),(245.,(1,3,5,8)))
        self.assertTrue(any(f!=h*c.fundamental for f,h in zip(frequencies,c.indices)))
        self.assertTrue(all(abs(p-h*c.fundamental)<=max(25.,.01*h*c.fundamental)
                            for p,h in zip(c.peak_frequencies,c.indices)))
        p=np.abs(np.fft.rfft((x.astype(float)-float(np.mean(x.astype(float))))*
                     np.array([.5-.5*math.cos(2*math.pi*j/N) for j in range(N)]),4096))**2
        bins=tuple(k for k in range(2049) if 80<=k*RATE/4096<=6000)
        union=tuple(k for k in bins if any(abs(k*RATE/4096-h*245)<=max(25.,.01*h*245) for h in range(1,13)))
        H=math.fsum(float(p[k]) for k in union)/math.fsum(float(p[k]) for k in bins)
        v=len(union)/len(bins)
        C=(H-v)/(1-v)
        self.assertAlmostEqual(result.coherence,C,places=12)
        self.assertGreater(result.intensity,0)
        self.assertLess(result.coherence,self.d._evaluator.evaluate(harmonics(245)).coherence)
        self.assertAlmostEqual(result.intensity,(C-.35)/.45)

    def test_amplitude_scaling_and_distinct_resolved_structures(self):
        e=self.d._evaluator
        a=e.evaluate(harmonics(430,a=.025))
        b=e.evaluate(harmonics(430,a=.125))
        self.assertGreater(a.intensity,0)
        self.assertAlmostEqual(a.coherence,b.coherence,places=7)
        for f in (195,385,655):
            with self.subTest(f=f):
                result=e.evaluate(harmonics(f,n=5))
                self.assertGreater(result.intensity,0)
                self.assertLessEqual(min(abs(c.fundamental-f) for c in result.candidates),10)

    def test_temporal_compatibility_and_two_distinct_windows(self):
        self.assertIsNone(self.assessment(0,harmonics(430))[0].intensity)
        self.assertGreater(self.assessment(N,harmonics(435))[0].intensity,0)
        self.assertIsNone(self.assessment(2*N,harmonics(630))[0].intensity)
        self.assertGreater(self.assessment(3*N,harmonics(630))[0].intensity,0)
        self.assertIsNone(self.assessment(4*N,harmonics(630,n=5))[0].intensity)

    def test_partitioning_exact_original_identity_and_no_overlapping_windows(self):
        # Different chunk boundaries (including a fractional-ns sample boundary)
        # preserve the same observations; two actual input IDs end up in both windows.
        x=harmonics(frames=2*N+417)
        inputs=[self.chunk(0,x[:4001]), self.chunk(4001,x[4001:])]
        out=[]
        for c in inputs: out.extend(self.d.process(c).signals)
        self.assertEqual(len(out),2)
        self.assertIsNone(out[0].intensity)
        self.assertGreater(out[1].intensity,0)
        evidence=self.d._last_support[-1]
        self.assertEqual((evidence.windows[0].start,evidence.windows[0].end), (0,N))
        self.assertEqual((evidence.windows[1].start,evidence.windows[1].end), (N,2*N))
        self.assertEqual((evidence.windows[0].started_at,evidence.windows[0].ended_at),(0,80_000_000))
        self.assertEqual((evidence.windows[1].started_at,evidence.windows[1].ended_at),(80_000_000,160_000_000))
        self.assertEqual(evidence.windows[1].spans,((inputs[0].id,N,4001),(inputs[1].id,4001,2*N)))
        expected=bliss_assessment_id(detector_id=self.detector,sensor_id=self.sensor,
                                    timeline_id=self.clock.timeline_id,registration=self.reg,
                                    frame_start=0,frame_end=2*N,raw_ids=tuple(c.id for c in inputs))
        self.assertEqual(out[1].id,expected)
        self.assertEqual(type(out[1]),LocalBlissState)
        with self.assertRaises(FrozenInstanceError): out[1].intensity=0
        with self.assertRaises(DetectorInputError): self.d.process(inputs[1])
        self.assertEqual(self.d.state,DetectorState.ACTIVE)
        other=self.new_detector()
        both=other.process(self.chunk(0,x[:2*N],planar=True)).signals
        self.assertAlmostEqual(both[1].intensity,out[1].intensity,places=12)
        self.assertNotEqual(both[1].id,out[1].id)

    def test_unknown_invalid_and_gap_reset(self):
        self.assertIsNone(self.assessment(0,harmonics())[0].intensity)
        self.assertGreater(self.assessment(N,harmonics())[0].intensity,0)
        missing=self.assessment(3*N,harmonics())
        self.assertEqual(tuple(s.intensity for s in missing),(None,None))
        self.assertGreater(self.assessment(4*N,harmonics())[0].intensity,0)
        self.assertIsNone(self.assessment(5*N,harmonics(),quality=AcquisitionQuality(overflow=True))[0].intensity)
        self.assertIsNone(self.assessment(6*N,harmonics())[0].intensity)
        self.assertIsNone(self.assessment(7*N,np.ones(N,dtype=np.float32))[0].intensity)
        invalid=harmonics(); invalid[20]=np.nan
        self.assertIsNone(self.assessment(8*N,invalid)[0].intensity)
        self.assertIsNone(self.assessment(9*N,harmonics())[0].intensity)
        self.assertIsNone(self.assessment(10*N,harmonics(),timing=EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None))[0].intensity)
        self.assertIsNone(self.assessment(11*N,harmonics())[0].intensity)
        self.assertIsNone(self.assessment(12*N,harmonics(),timing=interval(12*N,13*N,offset=1))[0].intensity)
        self.assertIsNone(self.assessment(13*N,harmonics())[0].intensity)
        self.assertGreater(self.assessment(14*N,harmonics())[0].intensity,0)

    def test_explicit_discontinuity_epoch_transition_and_terminal_unknown(self):
        self.assessment(0,harmonics())
        self.assertGreater(self.assessment(N,harmonics())[0].intensity,0)
        notice=SensorDiscontinuity(uuid4(),self.sensor,self.clock.now(),interval(2*N,3*N),
                    DiscontinuityReason.MISSING_DATA,AudioDiscontinuityDetails(self.reg,('mono',),2*N,3*N))
        self.assertIsNone(self.d.notify_discontinuity(notice).signals[0].intensity)
        self.assertIsNone(self.assessment(3*N,harmonics())[0].intensity)
        self.assertGreater(self.assessment(4*N,harmonics())[0].intensity,0)
        new=replace(self.reg,epoch_id='epoch-2')
        with self.assertRaises(DetectorInputError): self.assessment(0,harmonics(),reg=new)
        notice=SensorDiscontinuity(uuid4(),self.sensor,self.clock.now(),interval(5*N,5*N),
                    DiscontinuityReason.SOURCE_RESTART,AudioDiscontinuityDetails(self.reg,('mono',),next_registration=new))
        self.assertIsNone(self.d.notify_discontinuity(notice).signals[0].intensity)
        self.assertIsNone(self.assessment(0,harmonics(),reg=new,timing=interval(0,N,1_000_000_000))[0].intensity)
        self.assertGreater(self.assessment(N,harmonics(),reg=new,timing=interval(N,2*N,1_000_000_000))[0].intensity,0)
        self.assertIsNone(self.d.close().signals[0].intensity)
        self.assertEqual(self.d.close().signals,())
        with self.assertRaises(DetectorLifecycleError): self.assessment(0,harmonics())

    def test_invalid_configuration_registration_and_resource_bound(self):
        for kwargs in ({'coherence_onset':True},{'coherence_onset':float('nan')},
                       {'coherence_saturation':float('inf')},{'calibrated_band_power_floor':0},
                       {'tube_lobes':0},{'coherence_onset':.8},{'peak_floor_ratio':1}):
            with self.subTest(kwargs=kwargs),self.assertRaises(DetectorConfigurationError):
                HarmonicCoherenceProfile('generated','mono',**kwargs)
        for r in (replace(self.reg,source_id='other'),replace(self.reg,sample_rate_hz=44100),
                  replace(self.reg,channel_ids=('other',))):
            with self.subTest(r=r),self.assertRaises((DetectorInputError,ValueError)):
                self.assessment(0,harmonics(),reg=r)
        small=self.new_detector(limits=AudioBlissResourceLimits(max_input_duration_ns=80_000_000))
        with self.assertRaises(DetectorResourceError): small.process(self.chunk(0,harmonics(frames=N+1)))
        self.assertEqual(small.state,DetectorState.ACTIVE)
        self.assertEqual(len(small.process(self.chunk(0,harmonics())).signals),1)

    def test_independent_pain_and_distorted_harmonic_bliss(self):
        # Direct Math witness: identical generated sample bytes. The existing
        # Pain native API consumes unmapped capture; Bliss requires exact sync.
        # Full same-source native publication is tested separately in Core.
        p=AudioPainDetector(sensor_id=self.sensor,detector_id=uuid4(),clock=CounterClock(),
                            profile=StreamingAudioPainProfile(channel_ids=('mono',)))
        p.start()
        distorted=harmonics(430,a=.20,frames=2*N)
        raw=self.chunk(0,distorted)
        bliss=self.d.process(raw).signals
        pain=p.process(replace(raw,capture_interval=EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None))).signals
        self.assertIsNone(bliss[0].intensity)
        self.assertGreater(bliss[1].intensity,0)
        self.assertTrue(any(s.intensity is not None and s.intensity>0 for s in pain))
        stop=self.chunk(2*N,np.zeros(N,dtype=np.float32))
        pain_stop=p.process(replace(stop,capture_interval=EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None))).signals
        self.assertTrue(pain_stop)
        self.assertEqual(self.d.process(stop).signals[0].intensity,0)


if __name__ == '__main__':
    unittest.main()
