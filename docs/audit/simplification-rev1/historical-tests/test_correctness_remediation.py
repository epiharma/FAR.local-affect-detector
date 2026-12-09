"""Permanent F01--F04 regressions against public operations and constructors."""
import math
import pickle
import unittest
from dataclasses import dataclass, replace
from unittest.mock import patch
from uuid import UUID, uuid4

import numpy as np
from far_contracts import (
    AudioDiscontinuityDetails, AudioEvidenceSpan, AudioPayload, AudioRegistration,
    DetectorInputError, DetectorProcessingError, DetectorResourceError,
    DetectorState, DiscontinuityReason, EvidenceInterval, InterleavedAudio,
    LocalBliss, LocalPain, SensoryChunk, SensorDiscontinuity, TemporalStatus,
)
from far_local_affect_detector import (
    AssessmentStatus, AudioEvaluationContext, AudioPainDetector,
    AudioPainResourceLimits, ContributionStatus, LocalPainState,
    MechanismContribution, MechanismId, StreamingAudioPainProfile,
)

UNMAPPED = EvidenceInterval(TemporalStatus.UNSYNCHRONIZED, None, None, None)


class Clock:
    timeline_id = UUID(int=1)
    def __init__(self): self.ticks = 0
    def now(self):
        self.ticks += 1
        return self.ticks


class GapRemediationTests(unittest.TestCase):
    def setup_detector(self, channels=('ch0',), limits=None):
        self.sensor = uuid4()
        self.reg = AudioRegistration('source', 'session', 'epoch', 'adc', 48000, channels)
        self.d = AudioPainDetector(sensor_id=self.sensor, detector_id=uuid4(), clock=Clock(),
            profile=StreamingAudioPainProfile(channel_ids=channels), limits=limits)
        self.d.start()

    def process(self, start, count=480, value=.2, channels=None, registration=None):
        r = registration or self.reg
        ids = channels or r.channel_ids
        pcm = np.full((count, len(ids)), value, dtype=np.float32).tobytes()
        return self.d.process(SensoryChunk(uuid4(), self.sensor, UNMAPPED,
            AudioPayload(r, start, start+count, InterleavedAudio(ids, pcm))))

    def gap(self, start, stop=None, channels=None, registration=None):
        r = registration or self.reg
        details = AudioDiscontinuityDetails(r, channels or r.channel_ids,
            start if stop is not None else None, stop,
            None if stop is not None else start)
        return SensorDiscontinuity(uuid4(), self.sensor, 0, UNMAPPED,
            DiscontinuityReason.MISSING_DATA, details)

    def rejected_unchanged(self, notification):
        # Includes cursor, DSP buffers, schedules, exposure/lineage, Clock reads,
        # current values, UUID/key ledgers, registration, counters and lifecycle.
        before = pickle.dumps(self.d.__dict__, protocol=5)
        with self.assertRaises(DetectorInputError):
            self.d.notify_discontinuity(notification)
        self.assertEqual(pickle.dumps(self.d.__dict__, protocol=5), before)
        self.assertIs(self.d.state, DetectorState.ACTIVE)

    def test_f01_exact_future_notification_is_atomic_then_valid_input_resumes(self):
        self.setup_detector(); prior = self.process(0); frozen = repr(prior)
        self.rejected_unchanged(self.gap(10000, 10048))
        self.assertEqual(self.d._lanes['ch0'].cursor, 480)
        self.assertTrue(self.process(480).states)
        self.assertEqual(repr(prior), frozen)
        # Without the rejected report consuming the cursor, the actual long
        # hole is inferred on resume and must reset before valid silence.
        self.process(10048, 192, 0)
        self.assertEqual(self.d._lanes['ch0'].exposure, 0)

    def test_frontier_gaps_short_threshold_long_and_adjacent_coverage(self):
        for duration in (48, 7200, 7248):
            with self.subTest(duration=duration):
                self.setup_detector(); self.process(0, 384)
                exposure = self.d._lanes['ch0'].exposure
                self.d.notify_discontinuity(self.gap(384, 384+duration))
                self.assertEqual(self.d._lanes['ch0'].exposure, exposure if duration<=7200 else 0)
        self.setup_detector(); self.process(0, 384); exposure = self.d._lanes['ch0'].exposure
        self.d.notify_discontinuity(self.gap(384, 4000))
        self.d.notify_discontinuity(self.gap(4000, 7584))
        self.assertEqual(self.d._lanes['ch0'].exposure, exposure)  # total exactly 150ms
        self.d.notify_discontinuity(self.gap(7584, 7632))
        self.assertEqual(self.d._lanes['ch0'].exposure, 0)
        self.setup_detector();self.process(0,100)
        self.assertLess(self.d._frontier,self.d._lanes['ch0'].cursor)
        # Admission uses the received-sample cursor, not the last completed DSP endpoint.
        self.assertTrue(self.d.notify_discontinuity(self.gap(100,148)).states)

    def test_future_unknown_anchor_and_multichannel_frontiers(self):
        self.setup_detector(('ch0','ch1'))
        self.process(0, 480, channels=('ch0',)); self.process(0, 384, channels=('ch1',))
        self.rejected_unchanged(self.gap(480, 528))  # beyond ch1 only: reject entire operation
        self.rejected_unchanged(self.gap(481, channels=('ch0',)))
        self.d.notify_discontinuity(self.gap(480, 528, channels=('ch0',)))
        self.assertEqual(self.d._lanes['ch1'].cursor, 384)
        self.process(384, 144, channels=('ch1',))
        self.assertEqual(self.d._lanes['ch1'].cursor, 528)

    def test_first_source_observation_and_epoch_frontier(self):
        self.setup_detector()
        self.d.notify_discontinuity(self.gap(10000, 10048))  # no established cursor/evidence yet
        self.process(10048, 192)
        new = replace(self.reg, epoch_id='next')
        self.process(50000, 192, registration=new)
        self.rejected_unchanged(self.gap(60000, 60100, registration=new))
        self.process(50192, 192, registration=new)

    def build_history(self, open_other=False, trim=False, reset=False):
        self.setup_detector(); self.process(0)
        stop = 8000 if reset else 528
        original = self.gap(480, stop); self.d.notify_discontinuity(original)
        self.process(stop,value=0 if reset else .2)
        cursor = stop+480
        if trim:
            self.process(cursor, 9600,0 if reset else .2); cursor += 9600
            self.assertGreater(self.d._lanes['ch0'].origin, stop)
        if open_other:
            self.d.notify_discontinuity(self.gap(cursor, cursor+48)); cursor += 48
        return original, cursor

    def test_f02_contradiction_independent_of_availability_and_trim(self):
        for unavailable in (False, True):
            for trim in (False, True):
                for reset in (False,True):
                    with self.subTest(unavailable=unavailable, trim=trim, reset=reset):
                        original, cursor = self.build_history(unavailable, trim, reset)
                        self.rejected_unchanged(self.gap(480, max(1200,cursor+48)))
                        if reset:
                            self.assertEqual(self.d._lanes['ch0'].exposure,0)
                            self.assertEqual(self.d.notify_discontinuity(self.gap(480)).states,())
                        else:self.rejected_unchanged(self.gap(480))  # unsafe late unknown upgrade
                        self.assertEqual(self.d.notify_discontinuity(original).states, ())
                        self.assertEqual(self.d.notify_discontinuity(replace(original,id=uuid4())).states, ())
                        self.process(cursor, 192)

    def test_safe_refinement_unknown_upgrade_and_identity_conflicts(self):
        self.setup_detector(); self.process(0, 384)
        original = self.gap(384,432); self.d.notify_discontinuity(original)
        self.d.notify_discontinuity(self.gap(384,480))
        self.assertEqual(self.d._lanes['ch0'].cursor, 480)
        self.d.notify_discontinuity(self.gap(384))  # unknown upgrade of current gap
        self.assertEqual(self.d._lanes['ch0'].exposure, 0)
        self.process(480, 192); exposure = self.d._lanes['ch0'].exposure
        self.d.notify_discontinuity(self.gap(384))  # already-reset alias cannot reset again
        self.assertEqual(self.d._lanes['ch0'].exposure, exposure)
        self.rejected_unchanged(replace(original, details=AudioDiscontinuityDetails(self.reg,('ch0',),384,500)))

    def test_retired_epochs_and_channel_independence(self):
        self.setup_detector(('ch0','ch1')); self.process(0)
        old = self.gap(480,528,channels=('ch0',)); self.d.notify_discontinuity(old)
        self.process(528, channels=('ch0',)); self.process(480,528,channels=('ch1',))
        self.d.notify_discontinuity(self.gap(1008,1056,channels=('ch0',)))
        self.rejected_unchanged(self.gap(480,1200,channels=('ch0',)))
        self.assertEqual(self.d._lanes['ch1'].cursor,1008)
        new = replace(self.reg,epoch_id='next'); self.process(0,384,registration=new)
        self.assertEqual(self.d.notify_discontinuity(replace(old,id=uuid4())).states,())
        self.rejected_unchanged(self.gap(480,1200,channels=('ch0',)))

    def test_failure_after_mutation_and_cleanup_still_fail_stop(self):
        self.setup_detector(); prior = self.process(0); text = repr(prior)
        with patch.object(self.d,'_evaluate',side_effect=RuntimeError('injected')):
            with self.assertRaises(DetectorProcessingError):self.process(480)
        self.assertIs(self.d.state,DetectorState.FAILED)
        self.assertEqual(repr(prior),text); self.assertEqual(self.d.close().states,())
        self.assertEqual(self.d.close().states,())

    def test_ledger_cap_preserves_lifetime_aliases(self):
        self.setup_detector(limits=replace(AudioPainResourceLimits(),max_discontinuity_ids=1))
        original=self.gap(0,48);self.d.notify_discontinuity(original)
        self.assertEqual(self.d.notify_discontinuity(original).states,())
        before=pickle.dumps(self.d.__dict__,protocol=5)
        with self.assertRaises(DetectorResourceError):self.d.notify_discontinuity(replace(original,id=uuid4()))
        self.assertEqual(pickle.dumps(self.d.__dict__,protocol=5),before)


def state_fixture(channels=('ch0',), value=.25):
    registration=AudioRegistration('source','session','epoch','adc',48000,channels)
    chunk_id=UUID(int=10)
    spans=tuple(AudioEvidenceSpan(chunk_id,registration,0,100,(c,)) for c in channels)
    records=tuple(MechanismContribution(m,c,ContributionStatus.VALID,
        value if m is MechanismId.LEVEL else 0.,1,200,UNMAPPED,(spans[i],))
        for i,c in enumerate(channels) for m in MechanismId)
    return LocalPainState(uuid4(),uuid4(),uuid4(),1,AudioEvaluationContext(registration,100),2,
        2 if value>0 else None,AssessmentStatus.COMPLETE,value,value,value,records,(chunk_id,),UNMAPPED,spans)


class ProvenanceRemediationTests(unittest.TestCase):
    def test_f03_foreign_epoch_source_and_registration(self):
        state=state_fixture();record=state.mechanisms[0];span=record.source_evidence[0]
        for kwargs in ({'epoch_id':'foreign'},{'source_id':'foreign'},{'sample_rate_hz':44100},{'session_id':'foreign'}):
            with self.subTest(kwargs=kwargs):
                altered=replace(record,source_evidence=(replace(span,registration=replace(span.registration,**kwargs)),))
                with self.assertRaises(ValueError):replace(state,mechanisms=(altered,)+state.mechanisms[1:])

    def test_missing_dependency_wrong_chunk_projection_and_partial_coverage(self):
        state=state_fixture();span=state.source_evidence[0]
        for evidence,chunks in (((replace(span,stop_frame=99),),state.chunk_ids),
            ((replace(span,chunk_id=UUID(int=20)),),(UUID(int=20),)),
            (state.source_evidence,(UUID(int=20),))):
            with self.subTest(evidence=evidence,chunks=chunks):
                with self.assertRaises(ValueError):replace(state,source_evidence=evidence,chunk_ids=chunks)

    def test_invalid_channel_attribution_and_channel_coverage(self):
        state=state_fixture(('ch0','ch1'));record=state.mechanisms[0]
        with self.assertRaises(ValueError):replace(record,channel_id='ch1')
        with self.assertRaises(ValueError):replace(state,source_evidence=(state.source_evidence[0],))
        span=replace(state.source_evidence[0],channel_ids=('ch0','ch1'))
        self.assertEqual(replace(state,source_evidence=(span,)).source_evidence,(span,))

    def test_valid_merged_adjacent_and_overlapping_coverage(self):
        state=state_fixture();span=state.source_evidence[0]
        for ranges in (((0,100),),((0,50),(50,100)),((0,60),(40,100))):
            evidence=tuple(replace(span,start_frame=a,stop_frame=b) for a,b in ranges)
            self.assertEqual(replace(state,source_evidence=evidence).intensity,.25)
        records=tuple(replace(v,source_evidence=(replace(span,start_frame=i*10,stop_frame=i*10+20),)) for i,v in enumerate(state.mechanisms))
        self.assertEqual(replace(state,mechanisms=records).source_evidence,(span,))

    def test_merged_coverage_cannot_hide_a_hole(self):
        state=state_fixture();span=state.source_evidence[0]
        with self.assertRaises(ValueError):replace(state,source_evidence=(replace(span,stop_frame=49),replace(span,start_frame=50)))

    def test_complete_partial_zero_positive_and_historical_immutability(self):
        for value in (0.,.25):
            state=state_fixture(('ch0','ch1'),value);text=repr(state)
            original=state.mechanisms[1]
            unknown=replace(original,status=ContributionStatus.UNAVAILABLE,value=None,evidence_interval=None,source_evidence=())
            partial=replace(state,mechanisms=(state.mechanisms[0],unknown)+state.mechanisms[2:],assessment=AssessmentStatus.PARTIAL,intensity=None,possible_intensity_upper_bound=1.)
            self.assertIsNone(partial.intensity);self.assertEqual(partial.known_intensity_lower_bound,value)
            self.assertEqual(repr(state),text)

    def test_f04_duplicate_state_and_contributor_spans_rejected(self):
        state=state_fixture();span=state.source_evidence[0]
        with self.assertRaises(ValueError):replace(state,source_evidence=(span,span))
        with self.assertRaises(ValueError):replace(state.mechanisms[0],source_evidence=(span,span))

    def test_duplicate_pain_and_bliss_rejected_distinct_same_chunk_accepted(self):
        state=state_fixture();span=state.source_evidence[0]
        for cls in (LocalPain,LocalBliss):
            args=(uuid4(),state.sensor_id,state.detector_id,state.chunk_ids,2,UNMAPPED)
            with self.assertRaises(ValueError):cls(*args,(span,span),.25)
            evidence=(replace(span,stop_frame=50),replace(span,start_frame=50))
            self.assertEqual(cls(*args,evidence,.25).source_evidence,evidence)
            overlap=(replace(span,stop_frame=60),replace(span,start_frame=40))
            self.assertEqual(cls(*args,overlap,.25).source_evidence,overlap)

    def test_generic_immutable_unhashable_evidence(self):
        @dataclass(frozen=True)
        class GenericEvidence:
            value: int
            def __hash__(self):raise TypeError('modality evidence need not hash')
        for cls in (LocalPain,LocalBliss):
            args=(uuid4(),uuid4(),uuid4(),(uuid4(),),1,UNMAPPED)
            distinct=(GenericEvidence(1),GenericEvidence(2))
            self.assertEqual(cls(*args,distinct,.5).source_evidence,distinct)
            with self.assertRaises(ValueError):cls(*args,(GenericEvidence(1),GenericEvidence(1)),.5)


if __name__=='__main__':unittest.main()
