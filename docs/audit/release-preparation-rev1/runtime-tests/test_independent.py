"""Independent reviewer probes for the approved scalar affect architecture.

No production changes. Expected schedules/aggregation are derived here, not
imported from implementation-side tests. Run only after refactoring is ready.
"""
import dataclasses
import hashlib
import json
import math
import pickle
import sys
import time
import unittest
from pathlib import Path
from uuid import UUID,uuid4

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
import numpy as np
import far_contracts as fc
import far_local_affect_detector as lad
assert Path(fc.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), 'contracts source leakage'
assert Path(lad.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), 'detector source leakage'

class AuditClock:
    def __init__(self):self._timeline=uuid4();self.tick=100;self.calls=[]
    @property
    def timeline_id(self):return self._timeline
    def now(self):
        self.tick+=7;self.calls.append(self.tick);return self.tick

UNMAPPED=fc.EvidenceInterval(fc.TemporalStatus.UNSYNCHRONIZED,None,None,None)

def setup(channels=1,limits=None):
    ids=tuple(f'ch{i}' for i in range(channels));clock=AuditClock();sensor=uuid4()
    kwargs=dict(sensor_id=sensor,detector_id=uuid4(),clock=clock,profile=lad.StreamingAudioPainProfile(channel_ids=ids))
    if limits:kwargs['limits']=limits
    d=lad.AudioPainDetector(**kwargs);d.start()
    return d,fc.AudioRegistration('audit-source','audit-session','audit-epoch','audit-adc',48000,ids),sensor,clock

def chunk(reg,sensor,a,n,value=0.,channels=None):
    channels=channels or reg.channel_ids
    values=np.full((n,len(channels)),value,dtype=np.float32)
    return fc.SensoryChunk(uuid4(),sensor,UNMAPPED,fc.AudioPayload(reg,a,a+n,fc.InterleavedAudio(channels,values.tobytes())))

def gap(reg,sensor,a,b=None,channels=None,reason=None,next_reg=None):
    fields={f.name for f in dataclasses.fields(fc.AudioDiscontinuityDetails)}
    kwargs=dict(channel_ids=channels or reg.channel_ids)
    kwargs['previous_registration' if 'previous_registration' in fields else 'registration']=reg
    if next_reg is not None:pass
    elif b is None:
        if 'gap_anchor_frame' in fields:kwargs['gap_anchor_frame']=a
    else:kwargs.update(start_frame=a,stop_frame=b)
    if next_reg is not None:kwargs['next_registration']=next_reg
    details=fc.AudioDiscontinuityDetails(**kwargs)
    return fc.SensorDiscontinuity(uuid4(),sensor,123,UNMAPPED,reason or fc.DiscontinuityReason.MISSING_DATA,details)

def expected_evaluations(end):
    return sum(max(0,1+(end-window)//hop) for window,hop in ((288,96),(2304,576),(3840,960),(72,24),(768,192),(192,192)))

class IndependentAudit(unittest.TestCase):
    def test_exact_contracts_ownership_and_retirement(self):
        expected=['id','sensor_id','detector_id','detected_at','intensity']
        for cls in (fc.LocalPainState,fc.LocalBlissState):
            self.assertEqual([f.name for f in dataclasses.fields(cls)],expected)
            self.assertTrue(cls.__module__.startswith('far_contracts'))
        self.assertIsNot(fc.LocalPainState,fc.LocalBlissState)
        self.assertEqual([f.name for f in dataclasses.fields(fc.DetectorResultBatch)],['signals'])
        for module in (fc,lad):
            for name in ('LocalPain','LocalBliss','AudioPainStateBatch','MechanismContribution','AudioEvaluationContext','AssessmentStatus'):
                self.assertFalse(hasattr(module,name),name)

    def test_public_validation(self):
        ids=[uuid4(),uuid4(),uuid4()]
        for cls in (fc.LocalPainState,fc.LocalBlissState):
            for intensity in (None,0.,.5,1.):
                state=cls(*ids,0,intensity);self.assertEqual(state.intensity,intensity)
                with self.assertRaises((dataclasses.FrozenInstanceError,AttributeError)):state.intensity=.1
            for value in (float('nan'),float('inf'),-float('inf'),-.01,1.01,True,'0',10**1000):
                with self.assertRaises((ValueError,TypeError)):cls(*ids,0,value)
            for timestamp in (None,-1,True,.1,'0'):
                with self.assertRaises((ValueError,TypeError)):cls(*ids,timestamp,0.)
            for index in range(3):
                args=[*ids,0,0.];args[index]='bad'
                with self.assertRaises((ValueError,TypeError)):cls(*args)
        state=fc.LocalPainState(*ids,1,None);batch=fc.DetectorResultBatch((state,))
        with self.assertRaises((dataclasses.FrozenInstanceError,AttributeError)):batch.signals=()
        for contents in ([state],(object(),),(1,)):
            with self.assertRaises((ValueError,TypeError)):fc.DetectorResultBatch(contents)

    def test_partial_zero_repeated_cadence_and_timestamp(self):
        d,r,s,clock=setup();out=d.process(chunk(r,s,0,480))
        self.assertIs(type(out),fc.DetectorResultBatch)
        self.assertEqual(len(out.signals),expected_evaluations(480))
        self.assertGreater(len(out.signals),2)
        self.assertTrue(all(x.intensity==0. for x in out.signals))
        self.assertEqual(len({x.id for x in out.signals}),len(out.signals))
        self.assertTrue(all(x.detected_at in clock.calls for x in out.signals))
        self.assertEqual([x.detected_at for x in out.signals],sorted({x.detected_at for x in out.signals}))
        frozen=tuple(out.signals);d.close();self.assertEqual(frozen,out.signals)

    def test_independent_channels_maximum(self):
        d,r,s,_=setup(2)
        d.process(chunk(r,s,0,480,0.,('ch0',)))
        out=d.process(chunk(r,s,0,480,.8,('ch1',)))
        self.assertEqual(out.signals[-1].intensity,1.)
        self.assertEqual(d._lanes['ch0'].cursor,480)
        self.assertEqual(d._lanes['ch1'].cursor,480)
        d.close()

    def test_received_cursor_rejection_atomicity(self):
        d,r,s,_=setup();d.process(chunk(r,s,0,101))
        # 101 is deliberately not a mechanism endpoint.
        for a in (0,100):
            before=pickle.dumps(d.__dict__)
            with self.assertRaises(fc.DetectorInputError):d.process(chunk(r,s,a,10))
            self.assertEqual(before,pickle.dumps(d.__dict__))
        d.process(chunk(r,s,101,11));self.assertEqual(d._lanes['ch0'].cursor,112)
        d.close()

    def test_unknown_epoch_chunk_rejected_atomicity(self):
        d,r,s,_=setup();d.process(chunk(r,s,0,480))
        new=dataclasses.replace(r,epoch_id='not-authorized')
        before=pickle.dumps(d.__dict__)
        with self.assertRaises(fc.DetectorInputError):d.process(chunk(new,s,0,480))
        self.assertEqual(before,pickle.dumps(d.__dict__));d.close()

    def test_gap_duration_boundary(self):
        for frames,should_reset in ((7199,False),(7200,False),(7201,True)):
            d,r,s,_=setup();d.process(chunk(r,s,0,480,.2))
            self.assertGreater(d._lanes['ch0'].exposure,0)
            d.notify_discontinuity(gap(r,s,480,480+frames))
            self.assertEqual(d._lanes['ch0'].exposure==0,should_reset)
            d.close()

    def test_active_gap_idempotence_and_historical_rejection(self):
        d,r,s,_=setup();d.process(chunk(r,s,0,480,.2))
        first=gap(r,s,480,720);d.notify_discontinuity(first)
        after=pickle.dumps(d.__dict__)
        self.assertFalse(d.notify_discontinuity(first).signals)
        self.assertEqual(after,pickle.dumps(d.__dict__))
        self.assertFalse(d.notify_discontinuity(gap(r,s,480,720)).signals)
        d.process(chunk(r,s,720,480,.2))
        before=pickle.dumps(d.__dict__)
        with self.assertRaises(fc.DetectorInputError):d.notify_discontinuity(first)
        self.assertEqual(before,pickle.dumps(d.__dict__));d.close()

    def test_future_notification_and_historical_refinement_atomicity(self):
        d,r,s,_=setup();d.process(chunk(r,s,0,480,.2))
        before=pickle.dumps(d.__dict__)
        with self.assertRaises(fc.DetectorInputError):d.notify_discontinuity(gap(r,s,481,9000))
        self.assertEqual(before,pickle.dumps(d.__dict__))
        d.notify_discontinuity(gap(r,s,480,720));d.process(chunk(r,s,720,480,.2))
        d.notify_discontinuity(gap(r,s,1200,1440))
        before=pickle.dumps(d.__dict__)
        with self.assertRaises(fc.DetectorInputError):d.notify_discontinuity(gap(r,s,480,1300))
        self.assertEqual(before,pickle.dumps(d.__dict__));d.close()

    def test_unknown_reset_resume_independent_channel(self):
        d,r,s,_=setup(2);d.process(chunk(r,s,0,480,.2))
        other=d._lanes['ch1'].exposure
        d.notify_discontinuity(gap(r,s,480,channels=('ch0',)))
        self.assertEqual(d._lanes['ch0'].exposure,0.)
        self.assertEqual(d._lanes['ch1'].exposure,other)
        d.process(chunk(r,s,480,480,0.,('ch0',)))
        self.assertEqual(d._lanes['ch0'].cursor,960)
        before=pickle.dumps(d.__dict__)
        with self.assertRaises(fc.DetectorInputError):d.process(chunk(r,s,479,480,0.,('ch0',)))
        self.assertEqual(before,pickle.dumps(d.__dict__));d.close()

    def test_explicit_transition_complete_reset(self):
        d,r,s,clock=setup();d.process(chunk(r,s,0,480,.2))
        new=dataclasses.replace(r,epoch_id='authorized-next')
        notification=gap(r,s,480,reason=fc.DiscontinuityReason.SOURCE_RESTART,next_reg=new)
        identity=(d.sensor_id,d.detector_id,d.profile,d.clock)
        d.notify_discontinuity(notification)
        self.assertEqual((d.sensor_id,d.detector_id,d.profile,d.clock),identity)
        self.assertIs(d.state,fc.DetectorState.ACTIVE)
        self.assertEqual(d._registration,new)
        self.assertTrue(all(not l.raw and l.exposure==0 for l in d._lanes.values()))
        d.process(chunk(new,s,0,480,0.))
        before=pickle.dumps(d.__dict__)
        with self.assertRaises(fc.DetectorInputError):d.notify_discontinuity(notification)
        self.assertEqual(before,pickle.dumps(d.__dict__));d.close()

    def test_transition_rejects_nonoperative_gap_coordinates(self):
        d,r,s,_=setup();d.process(chunk(r,s,0,480,.2))
        new=dataclasses.replace(r,epoch_id='next')
        before=pickle.dumps(d.__dict__)
        for kwargs in (dict(start_frame=0,stop_frame=1),dict(gap_anchor_frame=0),dict(gap_anchor_frame=480)):
            with self.assertRaises((ValueError,TypeError)):
                fc.AudioDiscontinuityDetails(r,r.channel_ids,next_registration=new,**kwargs)
        self.assertEqual(before,pickle.dumps(d.__dict__));d.close()

    def test_no_provenance_or_lifetime_state(self):
        d,r,s,_=setup();d.process(chunk(r,s,0,480,.2))
        forbidden=('_chunks','_epochs','_notifications','_gaps')
        self.assertTrue(all(not hasattr(d,name) for name in forbidden))
        for lane in d._lanes.values():
            for name in ('lineage','provenance','provenance_stops'):
                self.assertFalse(hasattr(lane,name),name)
        for name in ('_union','_spans','_index_source','_reported_gap'):
            self.assertFalse(hasattr(d,name),name)
        d.close()

    def test_fail_stop_and_close_retry(self):
        d,r,s,clock=setup();clock.now=lambda: -1
        with self.assertRaises(fc.DetectorError):d.process(chunk(r,s,0,480))
        self.assertIs(d.state,fc.DetectorState.FAILED)
        d.close();self.assertIs(d.state,fc.DetectorState.CLOSED)
        self.assertFalse(d.close().signals)

    def test_analytic_exposure_short_fixture(self):
        d,r,s,_=setup();value=.2;load=((20*math.log10(value)+45)/35)**1.1
        for frame in range(0,48000,480):
            d.process(chunk(r,s,frame,480,value))
            lane=d._lanes['ch0'];elapsed=lane.exposure_end/48000
            expected=3.5*load*(-math.expm1(-elapsed/35))
            self.assertLess(abs(lane.exposure-expected),1e-8)
        d.close()

    def test_unavailable_lagged_snapshot_has_actual_timestamp(self):
        d,r,s,clock=setup(2)
        d.process(chunk(r,s,0,4800,.2,('ch0',)))
        d.notify_discontinuity(gap(r,s,4800,channels=('ch0',)))
        out=d.process(chunk(r,s,0,480,0.,('ch1',)))
        self.assertTrue(out.signals)
        self.assertTrue(all(v.intensity is None for v in out.signals))
        self.assertTrue(all(v.detected_at in clock.calls for v in out.signals))
        d.close()

    def test_output_resource_failure_no_partial_batch(self):
        limits=lad.AudioPainResourceLimits(max_states_per_operation=1)
        d,r,s,_=setup(limits=limits)
        with self.assertRaises(fc.DetectorResourceError):d.process(chunk(r,s,0,480))
        self.assertIs(d.state,fc.DetectorState.FAILED)
        d.close()

    def test_cleanup_failure_retry(self):
        d,r,s,_=setup();d.process(chunk(r,s,0,480,.2))
        class FailClearOnce(dict):
            failed=False
            def clear(self):
                if not self.failed:self.failed=True;raise RuntimeError('reviewer injected cleanup failure')
                return super().clear()
        d._lanes=FailClearOnce(d._lanes)
        with self.assertRaises(fc.DetectorProcessingError):d.close()
        self.assertIs(d.state,fc.DetectorState.FAILED)
        self.assertFalse(d.close().signals)
        self.assertIs(d.state,fc.DetectorState.CLOSED)

    def test_many_active_gap_and_epoch_cycles_are_bounded(self):
        d,r,s,_=setup();peak_keys=0
        for i in range(40):
            d.process(chunk(r,s,0,480,.2))
            d.notify_discontinuity(gap(r,s,480,channels=('ch0',)))
            new=dataclasses.replace(r,epoch_id='cycle-'+str(i))
            d.notify_discontinuity(gap(r,s,480,reason=fc.DiscontinuityReason.SOURCE_RECONFIGURATION,next_reg=new))
            r=new
            self.assertEqual(len(d._lanes),1)
            self.assertLessEqual(len(d._values),6)
            self.assertTrue(all(len(l.raw)<=7200 for l in d._lanes.values()))
            peak_keys=max(peak_keys,len(d.__dict__))
        self.assertLessEqual(peak_keys,20)
        self.assertFalse(any(isinstance(v,(list,set)) for v in d.__dict__.values()))
        d.close()

    def test_explicit_lpb40_subset_and_expiry_oracle(self):
        from far_local_affect_detector.contracts import _MechanismId as M,_Contribution
        d,r,s,clock=setup(2);d._bind(r)
        d._values={(M.LEVEL,'ch0'):_Contribution(.4,100),(M.FREQUENCY,'ch0'):_Contribution(.2,100),(M.LEVEL,'ch1'):_Contribution(.3,100)}
        self.assertAlmostEqual(d._snapshot(10).intensity,.52,places=14)
        d._values[M.LEVEL,'ch1']=_Contribution(.9,100)
        self.assertEqual(d._snapshot(10).intensity,.9)
        self.assertIsNone(d._snapshot(100).intensity)
        d._values[M.LEVEL,'ch0']=_Contribution(0.,200)
        self.assertEqual(d._snapshot(101).intensity,0.)
        d.close()

if __name__=='__main__':
    start=time.perf_counter();cpu=time.process_time()
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(IndependentAudit)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    fingerprints={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ('FAR.contracts/src/far_contracts','FAR.local-affect-detector/src/far_local_affect_detector') for p in (ROOT/folder).glob('*.py')}
    output=dict(tests=result.testsRun,passed=result.wasSuccessful(),failures=[dict(test=str(t),trace=trace) for t,trace in result.failures],errors=[dict(test=str(t),trace=trace) for t,trace in result.errors],wall=time.perf_counter()-start,cpu=time.process_time()-cpu,fingerprints=fingerprints,independence='Reviewer agent did not implement refactor or use implementation-side expected outputs; numerical short fixture analytic, schedule count locally derived. Does not replace complete stress/exposure/performance evidence.')
    (HERE/'results.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    raise SystemExit(not result.wasSuccessful())
