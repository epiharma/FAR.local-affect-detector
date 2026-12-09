"""Lifecycle, admission and exact finite-session resource guarantees."""
from dataclasses import replace
from uuid import uuid4
from unittest.mock import patch
import numpy as np
from far_contracts import *
from far_local_affect_detector import *
from test_detector import Harness


class SafetyTests(Harness):
    def gap(self,a,b=None,**kw):
        details=AudioDiscontinuityDetails(self.reg,('ch0',),a,b) if b is not None else AudioDiscontinuityDetails(self.reg,('ch0',),gap_anchor_frame=a)
        return SensorDiscontinuity(uuid4(),self.sensor,0,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),kw.get('reason',DiscontinuityReason.MISSING_DATA),details)

    def test_refinements_and_conflicts_are_atomic(self):
        d=self.detector();d.process(self.chunk(np.full(480,.2)))
        g=self.gap(480,528);d.notify_discontinuity(g)
        d.process(self.chunk(np.full(480,.2),528));seq=d._sequence;e=d._lanes['ch0'].exposure
        self.assertEqual(d.notify_discontinuity(replace(g,id=uuid4())).states,())
        self.assertEqual(d.notify_discontinuity(self.gap(500,520)).states,())
        for bad in (replace(g,details=AudioDiscontinuityDetails(self.reg,('ch0',),480,1200)),self.gap(480),replace(g,reason=DiscontinuityReason.INVALID_DATA)):
            with self.assertRaises(DetectorInputError):d.notify_discontinuity(bad)
            self.assertEqual(d._sequence,seq);self.assertEqual(d._lanes['ch0'].exposure,e);self.assertIs(d.state,DetectorState.ACTIVE)

    def test_known_gap_equality_freezes_unknown_resets_once(self):
        for frames,reset in ((7200,False),(7248,True)):
            d=self.detector();d.process(self.chunk(np.full(384,.2)));e=d._lanes['ch0'].exposure
            d.notify_discontinuity(self.gap(384,384+frames))
            self.assertEqual(d._lanes['ch0'].exposure,0 if reset else e)
        d=self.detector();d.process(self.chunk(np.full(384,.2)));g=self.gap(384)
        d.notify_discontinuity(g);self.assertEqual(d._lanes['ch0'].exposure,0)
        d.process(self.chunk(np.full(384,.2),384));e=d._lanes['ch0'].exposure
        d.notify_discontinuity(replace(g,id=uuid4()));self.assertEqual(d._lanes['ch0'].exposure,e)

    def test_finite_lineage_limit_does_not_forget_old_load(self):
        d=self.detector(limits=replace(AudioPainResourceLimits(),max_retained_chunk_records=4))
        with self.assertRaises(DetectorResourceError):
            for a in range(0,4800,480):d.process(self.chunk(np.full(480,.2),a))
        self.assertIs(d.state,DetectorState.FAILED);d.close()

    def test_numerical_underflow_does_not_forget_decay_evidence(self):
        p=StreamingAudioPainProfile();p=replace(p,exposure=replace(p.exposure,accumulation_per_second=1e6,recovery_seconds=1e-6,exposure_response=PowerResponse(.1,.9,1)))
        d=self.detector(profile=p);ids=set();out=None
        for start,value in ((0,.2),(192,0),(384,0)):
            chunk=self.chunk(np.full(192,value),start);ids.add(chunk.id);out=d.process(chunk)
        self.assertEqual(d._lanes['ch0'].exposure,0)
        record=next(v for v in out.states[-1].mechanisms if v.mechanism is MechanismId.EXPOSURE)
        self.assertEqual({s.chunk_id for s in record.source_evidence},ids)

    def test_logical_bytes_and_notification_caps(self):
        d=self.detector(limits=replace(AudioPainResourceLimits(),max_logical_state_bytes=1024))
        with self.assertRaises(DetectorResourceError):d.process(self.chunk(np.zeros(480)))
        self.assertIs(d.state,DetectorState.FAILED)
        d=self.detector(limits=replace(AudioPainResourceLimits(),max_discontinuity_ids=1));g=self.gap(0,48);d.notify_discontinuity(g)
        self.assertEqual(d.notify_discontinuity(g).states,())
        with self.assertRaises(DetectorResourceError):d.notify_discontinuity(replace(g,id=uuid4()))
        self.assertIs(d.state,DetectorState.ACTIVE)
        for name in ('max_retained_source_spans','max_batch_span_references'):
            d=self.detector(limits=replace(AudioPainResourceLimits(),**{name:1}))
            with self.assertRaises(DetectorResourceError):d.process(self.chunk(np.zeros(480)))
            self.assertIs(d.state,DetectorState.FAILED)

    def test_clock_fault_and_all_lifecycle_entries(self):
        d=AudioPainDetector(sensor_id=self.sensor,detector_id=uuid4(),clock=self.clock.view)
        with self.assertRaises(DetectorLifecycleError):d.process(self.chunk(np.zeros(48)))
        self.assertEqual(d.close().states,());self.assertIs(d.state,DetectorState.CLOSED)
        with self.assertRaises(DetectorLifecycleError):d.start()
        d=self.detector()
        with self.assertRaises(DetectorLifecycleError):d.start()
        with patch.object(d,'_now',side_effect=RuntimeError('Clock fault')):
            with self.assertRaises(DetectorProcessingError):d.process(self.chunk(np.zeros(480)))
        self.assertIs(d.state,DetectorState.FAILED);d.close()

    def test_epoch_reuse_and_read_only_identity(self):
        d=self.detector();d.process(self.chunk(np.zeros(480),10000));self.assertEqual(len(d._gaps),0)
        g=self.gap(10480,10528);d.notify_discontinuity(g)
        r=replace(self.reg,epoch_id='epoch2');d.process(self.chunk(np.zeros(480),reg=r))
        self.assertEqual(d.notify_discontinuity(g).states,())
        self.assertEqual(d.notify_discontinuity(replace(g,id=uuid4())).states,())
        with self.assertRaises(DetectorInputError):d.notify_discontinuity(self.gap(10480,11000))
        with self.assertRaises(DetectorInputError):d.process(self.chunk(np.zeros(480)))
        for field in ('sensor_id','detector_id','profile','limits','clock','state'):
            with self.assertRaises(AttributeError):setattr(d,field,None)
        large=self.detector();out=large.process(self.chunk(np.zeros(480),2**80)).states
        self.assertTrue(out);self.assertEqual(out[-1].context.frontier_frame,2**80+480)

    def test_state_and_profile_validation(self):
        d=self.detector();s=d.process(self.chunk(np.zeros(4800))).states[-1]
        with self.assertRaises(ValueError):replace(s,intensity=-1)
        with self.assertRaises(ValueError):replace(s,mechanisms=())
        with self.assertRaises(ValueError):AudioPainStateBatch((object(),))
        with self.assertRaises(ValueError):AudioEvaluationContext(self.reg,None)
        with self.assertRaises(ValueError):replace(s,known_intensity_lower_bound=None)
        with self.assertRaises(ValueError):replace(s,evaluated_at=None)
        for args in ((True,1,1),(0,1,10**400),(0,float('nan'),1)):
            with self.assertRaises(DetectorConfigurationError):PowerResponse(*args)
        with self.assertRaises(DetectorConfigurationError):replace(d.profile,exposure=replace(d.profile.exposure,accumulation_per_second=1e308,recovery_seconds=1e308))

    def test_full_admission_and_channel_order(self):
        with self.assertRaises(ValueError):AudioPayload(self.reg,0,1,object())
        with self.assertRaises(ValueError):SensorDiscontinuity(uuid4(),self.sensor,0,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),DiscontinuityReason.MISSING_DATA,[])
        d=self.detector();bad=replace(self.reg,sample_rate_hz=1)
        with self.assertRaises(DetectorInputError):d.notify_discontinuity(replace(self.gap(0),details=AudioDiscontinuityDetails(bad,('ch0',),gap_anchor_frame=0)))
        self.assertIsNone(d._registration)
        r=replace(self.reg,channel_ids=('ch0','ch1'));p=StreamingAudioPainProfile(channel_ids=r.channel_ids)
        def result(order):
            x=np.zeros((4800,2));x[:,0]=.4*np.sin(np.arange(4800)*2*np.pi*1000/48000)
            audio=PlanarAudio(order,tuple(x[:,r.channel_ids.index(c)].astype(np.float32).tobytes() for c in order))
            chunk=SensoryChunk(uuid4(),self.sensor,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(r,0,4800,audio))
            return [(s.context.frontier_frame,s.intensity,s.known_intensity_lower_bound) for s in self.detector(profile=p).process(chunk).states]
        self.assertEqual(result(r.channel_ids),result(tuple(reversed(r.channel_ids))))

    def test_invalid_multichannel_layout_and_partition_equivalence(self):
        reg=replace(self.reg,channel_ids=('ch0','ch1'));profile=StreamingAudioPainProfile(channel_ids=reg.channel_ids)
        x=np.zeros((4800,2),dtype=np.float32);x[500:650,1]=np.nan;x[1000:1100,0]=.8;x[2500:2700,0]=np.inf
        def run(order,size):
            d=self.detector(profile=profile);out=[]
            for start in range(0,len(x),size):
                z=x[start:start+size];audio=PlanarAudio(order,tuple(z[:,reg.channel_ids.index(c)].tobytes() for c in order))
                chunk=SensoryChunk(uuid4(),self.sensor,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(reg,start,start+len(z),audio))
                out.extend(d.process(chunk).states)
            return [(s.context.frontier_frame,s.intensity,s.known_intensity_lower_bound,tuple((v.mechanism,v.channel_id,v.status,v.value) for v in s.mechanisms)) for s in out]
        self.assertEqual(run(reg.channel_ids,4800),run(tuple(reversed(reg.channel_ids)),37))

