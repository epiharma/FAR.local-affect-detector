"""Current scalar-contract regressions; historical assertions are archived with migration evidence."""
import math,unittest
from dataclasses import fields,replace,FrozenInstanceError
from uuid import UUID,uuid4
import numpy as np
import far_contracts as fc
from far_contracts import *
from far_local_affect_detector import AudioPainDetector,AudioPainResourceLimits,StreamingAudioPainProfile
from far_local_affect_detector.detector import MechanismId,_Contribution

class CounterClock:
    timeline_id=UUID(int=1)
    def __init__(self):self.t=0
    def now(self):self.t+=1;return self.t

class ScalarTests(unittest.TestCase):
    def setUp(self):
        self.clock=CounterClock();self.sensor=uuid4();self.reg=AudioRegistration('s','run','epoch','adc',48000,('a','b'))
        self.d=AudioPainDetector(sensor_id=self.sensor,detector_id=uuid4(),clock=self.clock,profile=StreamingAudioPainProfile(channel_ids=('a','b')));self.d.start()
        self.interval=EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None)
    def chunk(self,start,n=480,reg=None,channel=('a',),value=0):
        return SensoryChunk(uuid4(),self.sensor,self.interval,AudioPayload(reg or self.reg,start,start+n,InterleavedAudio(channel,np.full((n,len(channel)),value,dtype=np.float32).tobytes())))
    def notice(self,a,b=None):
        details=AudioDiscontinuityDetails(self.reg,('a',),a,b) if b is not None else AudioDiscontinuityDetails(self.reg,('a',),gap_anchor_frame=a)
        return SensorDiscontinuity(uuid4(),self.sensor,0,self.interval,DiscontinuityReason.MISSING_DATA,details)
    def test_exact_shared_shapes(self):
        for cls in (LocalPainState,LocalBlissState):self.assertEqual([f.name for f in fields(cls)],['id','sensor_id','detector_id','detected_at','intensity'])
        for name in ('LocalPain','LocalBliss'):self.assertFalse(hasattr(fc,name))
    def test_valid_states_and_freezing(self):
        for cls in (LocalPainState,LocalBlissState):
            for value in (None,0.,.5,1.):
                s=cls(uuid4(),self.sensor,uuid4(),0,value)
                self.assertEqual(DetectorResultBatch((s,)).signals,(s,))
                with self.assertRaises(FrozenInstanceError):s.intensity=1
    def test_reject_contract_mutations(self):
        s=LocalPainState(uuid4(),self.sensor,uuid4(),0,None)
        for k,values in dict(id=(None,1),sensor_id=(None,),detector_id=(None,),detected_at=(None,-1,True,0.),intensity=(True,-1,2,math.nan,math.inf,-math.inf,'0')).items():
            for value in values:
                with self.subTest(k=k,value=value),self.assertRaises(ValueError):replace(s,**{k:value})
        for v in ([s],(object(),),(s,LocalBlissState(uuid4(),self.sensor,uuid4(),0,0))):
            with self.assertRaises(ValueError):DetectorResultBatch(v)
    def test_progressive_zero_repeated_time(self):
        signals=self.d.process(self.chunk(0)).signals
        self.assertTrue(signals);self.assertTrue(all(s.intensity==0 for s in signals));self.assertEqual(len({s.id for s in signals}),len(signals))
        self.assertEqual([s.detected_at for s in signals],list(range(2,2+len(signals))))
    def test_valid_subset_none_and_channel_max(self):
        self.assertIsNone(self.d._snapshot(0).intensity)
        self.d._values[MechanismId.LEVEL,'a']=_Contribution(.4,100)
        self.d._values[MechanismId.FREQUENCY,'a']=_Contribution(.2,100)
        self.assertAlmostEqual(self.d._snapshot(0).intensity,.52)
        self.d._values[MechanismId.LEVEL,'b']=_Contribution(.8,100)
        self.assertAlmostEqual(self.d._snapshot(0).intensity,.8)
        self.assertIsNone(self.d._snapshot(100).intensity)
    def test_received_cursor_not_evaluation_frontier(self):
        self.d.process(self.chunk(0,n=100));before=repr(self.d._lanes)
        for a in (0,99):
            with self.assertRaises(DetectorInputError):self.d.process(self.chunk(a))
            self.assertEqual(repr(self.d._lanes),before)
    def test_gap_f01_f02(self):
        self.d.process(self.chunk(0));before=repr(self.d._lanes)
        with self.assertRaises(DetectorInputError):self.d.notify_discontinuity(self.notice(600,700))
        self.assertEqual(repr(self.d._lanes),before)
        notice=self.notice(480,600);self.d.notify_discontinuity(notice)
        self.assertEqual(self.d.notify_discontinuity(replace(notice,id=uuid4())).signals,())
        self.d.process(self.chunk(600))
        for n in (notice,self.notice(480,1200)):
            with self.assertRaises(DetectorInputError):self.d.notify_discontinuity(n)
    def test_unknown_reset_resume(self):
        self.d.process(self.chunk(0,value=.8));self.d._lanes['a'].exposure=.6
        self.d.notify_discontinuity(self.notice(480));self.assertEqual(self.d._lanes['a'].exposure,0)
        self.d.process(self.chunk(480));self.assertFalse(self.d._lanes['a'].unavailable)
        self.assertIsNone(self.d._lanes['a'].gap_start)
    def test_gap_boundary(self):
        for gap in (7199,7200,7201):
            self.setUp();self.d.process(self.chunk(0));self.d._lanes['a'].exposure=.6
            self.d.notify_discontinuity(self.notice(480,480+gap));self.assertAlmostEqual(self.d._lanes['a'].exposure,0 if gap>7200 else .6*math.exp(-.002/35))
    def test_explicit_transition_atomic_reset(self):
        self.d.process(self.chunk(0,value=.8));new=replace(self.reg,epoch_id='next')
        with self.assertRaises(DetectorInputError):self.d.process(self.chunk(480,reg=new))
        oldclock=self.d.clock;oldid=self.d.detector_id
        details=AudioDiscontinuityDetails(self.reg,self.reg.channel_ids,next_registration=new)
        notice=SensorDiscontinuity(uuid4(),self.sensor,0,self.interval,DiscontinuityReason.SOURCE_RESTART,details)
        self.d.notify_discontinuity(notice)
        self.assertIs(self.d.clock,oldclock);self.assertEqual(self.d.detector_id,oldid);self.assertEqual(self.d._values,{})
        self.assertTrue(all(l.exposure==0 and l.cursor==0 and not l.raw for l in self.d._lanes.values()))
        with self.assertRaises(DetectorInputError):self.d.notify_discontinuity(notice)
        self.d.process(self.chunk(0,reg=new))
    def test_transition_contract_rejects_coordinates(self):
        with self.assertRaises(ValueError):AudioDiscontinuityDetails(self.reg,self.reg.channel_ids,0,1,next_registration=replace(self.reg,epoch_id='next'))
    def test_epoch_and_gap_no_ledgers(self):
        for name in ('_chunks','_epochs','_gaps','_notifications','_sequence'):self.assertFalse(hasattr(self.d,name))
        self.d.process(self.chunk(0));self.assertFalse(hasattr(self.d._lanes['a'],'lineage'))
    def test_lifecycle_and_cleanup_retry(self):
        with self.assertRaises(DetectorLifecycleError):self.d.start()
        self.d.close();self.assertEqual(self.d.close().signals,())
        with self.assertRaises(DetectorLifecycleError):self.d.process(self.chunk(0))
    def test_clock_fault_fail_stop(self):
        self.clock.t=-10
        with self.assertRaises(DetectorProcessingError):self.d.process(self.chunk(0))
        self.assertIs(self.d.state,DetectorState.FAILED);self.d.close()
    def test_resource_failure(self):
        self.d=AudioPainDetector(sensor_id=self.sensor,detector_id=uuid4(),clock=self.clock,profile=StreamingAudioPainProfile(channel_ids=('a','b')),limits=replace(AudioPainResourceLimits(),max_states_per_operation=1));self.d.start()
        with self.assertRaises(DetectorResourceError):self.d.process(self.chunk(0))
        self.assertIs(self.d.state,DetectorState.FAILED)
    def test_schedule_counts_all_rates_channels(self):
        for rate in (8000,16000,24000,44100,48000,96000):
            for count in (1,2,4):
                ids=tuple('ch'+str(i) for i in range(count));reg=replace(self.reg,sample_rate_hz=rate,channel_ids=ids)
                d=AudioPainDetector(sensor_id=self.sensor,detector_id=uuid4(),clock=CounterClock(),profile=StreamingAudioPainProfile(channel_ids=ids));d.start()
                n=rate//10;expected=0
                for spec in d._specs.values():
                    window=(spec.schedule.window_ns*rate+500000000)//1000000000;j=0
                    while window+j*spec.schedule.hop_ns*rate//1000000000<=n:j+=1
                    expected+=j*count
                value=SensoryChunk(uuid4(),self.sensor,self.interval,AudioPayload(reg,0,n,InterleavedAudio(ids,bytes(n*count*4))))
                self.assertEqual(len(d.process(value).signals),expected);d.close()
    def test_layout_and_partition_scalar_equivalence(self):
        ids=('a','b');x=np.random.default_rng(42).normal(0,.01,(4800,2)).astype(np.float32);results=[]
        for planar,block in ((False,480),(True,37)):
            d=AudioPainDetector(sensor_id=self.sensor,detector_id=uuid4(),clock=CounterClock(),profile=StreamingAudioPainProfile(channel_ids=ids));d.start();values=[]
            for a in range(0,len(x),block):
                z=x[a:a+block];audio=PlanarAudio(ids,tuple(z[:,i].tobytes() for i in range(2))) if planar else InterleavedAudio(ids,z.tobytes())
                values.extend(s.intensity for s in d.process(SensoryChunk(uuid4(),self.sensor,self.interval,AudioPayload(self.reg,a,a+len(z),audio))).signals)
            values.extend(s.intensity for s in d.close().signals);results.append(values)
        self.assertEqual(results[0],results[1])
