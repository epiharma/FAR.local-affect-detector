import unittest, math
from dataclasses import replace
from uuid import uuid4
from unittest.mock import patch
import numpy as np
from far_contracts import *
from far_clock import AgentClock, ManualTimeSource
from far_local_affect_detector import *

class Harness(unittest.TestCase):
 def setUp(self):
  self.sensor=uuid4();self.source=ManualTimeSource();self.clock=AgentClock(self.source);self.clock.start();self.reg=AudioRegistration('source','session','epoch','adc',48000,('ch0',))
 def detector(self,**kw):
  d=AudioPainDetector(sensor_id=self.sensor,detector_id=uuid4(),clock=self.clock.view,**kw);d.start();return d
 def chunk(self,x,start=0,planar=False,reg=None):
  x=np.asarray(x,dtype=np.float32);x=x.reshape(-1,1) if x.ndim==1 else x;r=reg or self.reg
  a=PlanarAudio(r.channel_ids,tuple(x[:,i].tobytes() for i in range(x.shape[1]))) if planar else InterleavedAudio(r.channel_ids,x.tobytes())
  return SensoryChunk(uuid4(),self.sensor,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(r,start,start+len(x),a))
class Tests(Harness):
 def test_zero_and_repeated_states(self):
  d=self.detector();v=d.process(self.chunk(np.zeros(4800))).states
  self.assertGreater(len(v),200);zeros=[s for s in v if s.assessment is AssessmentStatus.COMPLETE];self.assertGreater(len(zeros),10)
  self.assertTrue(all(s.intensity==0 and s.detected_at is None for s in zeros));self.assertTrue(all(s.intensity is None for s in v if s.assessment is AssessmentStatus.PARTIAL))
  self.assertEqual([s.sequence for s in v],list(range(1,len(v)+1)))
 def test_progressive_and_positive_timestamps(self):
  d=self.detector();self.source.advance(55);v=d.process(self.chunk(np.full(480,.9))).states
  self.assertTrue(any(s.known_intensity_lower_bound>0 for s in v));self.assertTrue(all(s.assessment is AssessmentStatus.PARTIAL for s in v));self.assertTrue(all(s.detected_at==55 for s in v if s.known_intensity_lower_bound>0))
 def test_partition_and_layout(self):
  x=np.sin(2*np.pi*1000*np.arange(4800)/48000)*.3
  def run(size,planar):
   d=self.detector();out=[]
   for a in range(0,len(x),size):out.extend(d.process(self.chunk(x[a:a+size],a,planar)).states)
   return [(s.context.frontier_frame,s.intensity,s.known_intensity_lower_bound,s.assessment)for s in out]
  self.assertEqual(run(4800,False),run(480,True));self.assertEqual(run(37,False),run(4800,True))
 def test_input_rejection_atomicity(self):
  d=self.detector();d.process(self.chunk(np.zeros(480)));seq=d._sequence
  with self.assertRaises(DetectorInputError):d.process(self.chunk(np.zeros(48)))
  self.assertEqual(d._sequence,seq);self.assertIs(d.state,DetectorState.ACTIVE)
  c=self.chunk(np.zeros(48),480);mapped=replace(c,capture_interval=EvidenceInterval(TemporalStatus.SYNCHRONIZED,0,1,0))
  with self.assertRaises(DetectorInputError):d.process(mapped)
  with self.assertRaises(DetectorResourceError):d.process(self.chunk(np.zeros(13000),480))
  self.assertIs(d.state,DetectorState.ACTIVE)
 def test_gap_alias_and_unknown_anchor(self):
  d=self.detector();d.process(self.chunk(np.ones(480)*.2));g=SensorDiscontinuity(uuid4(),self.sensor,0,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),DiscontinuityReason.MISSING_DATA,AudioDiscontinuityDetails(self.reg,('ch0',),480,960))
  d.notify_discontinuity(g);before=d._sequence;d.notify_discontinuity(replace(g,id=uuid4()));self.assertEqual(before,d._sequence)
  with self.assertRaises(ValueError):AudioDiscontinuityDetails(self.reg,('ch0',))
 def test_fail_stop_and_cleanup(self):
  d=self.detector()
  with patch.object(d,'_evaluate',side_effect=RuntimeError('DSP fault')):
   with self.assertRaises(DetectorProcessingError):d.process(self.chunk(np.zeros(480)))
  self.assertIs(d.state,DetectorState.FAILED)
  with self.assertRaises(DetectorLifecycleError):d.process(self.chunk(np.zeros(48)))
  self.assertEqual(d.close().states,());self.assertEqual(d.close().states,())
 def test_cleanup_retry_no_final_replay(self):
  d=self.detector();d.process(self.chunk(np.zeros(100)))
  with patch.object(d,'_cleanup',side_effect=RuntimeError('cleanup fault')):
   with self.assertRaises(DetectorProcessingError):d.close()
  seq=d._sequence;d.close();self.assertEqual(d._sequence,seq);self.assertIs(d.state,DetectorState.CLOSED)
 def test_batch_cap_failure(self):
  d=self.detector(limits=replace(AudioPainResourceLimits(),max_states_per_operation=1))
  with self.assertRaises(DetectorResourceError):d.process(self.chunk(np.zeros(480)))
  self.assertIs(d.state,DetectorState.FAILED)
 def test_response_and_exposure_equation(self):
  r=PowerResponse(1,3,2);self.assertEqual([r(x) for x in (0,1,2,3,4)],[0,0,.25,1,1])
  e=0.;S=(18/35)**1.1
  for _ in range(7500):e=e*math.exp(-.004/35)+.1*35*S*(-math.expm1(-.004/35))
  self.assertAlmostEqual(e,.1*35*S*(-math.expm1(-30/35)),places=11)
 def test_instances_and_multichannel(self):
  reg=replace(self.reg,channel_ids=('ch0','ch1'));profile=StreamingAudioPainProfile(channel_ids=reg.channel_ids)
  d=self.detector(profile=profile);x=np.full(480,.9);out=d.process(self.chunk(np.column_stack((x,-x)),reg=reg)).states
  self.assertTrue(any(s.known_intensity_lower_bound==1 for s in out));other=self.detector();self.assertEqual(other._sequence,0)
 def test_frozen_bytes_and_time(self):
  with self.assertRaises(ValueError):InterleavedAudio(('ch0',),bytearray(4))
  with self.assertRaises(ValueError):EvidenceInterval(TemporalStatus.SYNCHRONIZED,True,1,0)
  with self.assertRaises(DetectorConfigurationError):StreamingAudioPainProfile(measurement_mode='calibrated')
 def test_final_partial_exposure_and_idempotence(self):
  d=self.detector();d.process(self.chunk(np.ones(100)*.3));v=d.close().states;self.assertTrue(v);self.assertEqual(d.close().states,())

class Extended(Harness):
 def test_deep_immutable_envelope(self):
  with self.assertRaises(ValueError):SensoryChunk(uuid4(),self.sensor,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),[])
 def test_exposure_pipeline_and_exact_lineage(self):
  p=StreamingAudioPainProfile();p=replace(p,exposure=replace(p.exposure,accumulation_per_second=100,recovery_seconds=.035),frequency=replace(p.frequency,knots_hz_gain_db=((100.,0.),(22000.,0.))))
  d=self.detector(profile=p);out=[];inputs={}
  for a in range(0,4800,480):
   x=np.sqrt(2)*10**(-27/20)*np.sin(2*np.pi*1000*np.arange(a,a+480)/48000);chunk=self.chunk(x,a);inputs[chunk.id]=(a,a+480);out.extend(d.process(chunk).states)
  positive=[v for v in out if v.known_intensity_lower_bound>0];self.assertTrue(positive);self.assertEqual(positive[0].context.frontier_frame,1152)
  self.assertGreater(len(positive[-1].chunk_ids),1)
  for state in out:
   for span in state.source_evidence:
    a,b=inputs[span.chunk_id];self.assertTrue(a<=span.start_frame<span.stop_frame<=b)
 def test_gap_freeze_reset_and_invalid_runs(self):
  d=self.detector();d.process(self.chunk(np.ones(480)*.2));e=d._lanes['ch0'].exposure
  def notify(a,b):
   g=SensorDiscontinuity(uuid4(),self.sensor,0,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),DiscontinuityReason.MISSING_DATA,AudioDiscontinuityDetails(self.reg,('ch0',),a,b));d.notify_discontinuity(g)
  notify(480,528);e_after_fragment=d._lanes['ch0'].exposure;self.assertGreater(e_after_fragment,e)
  # The valid 2ms tail is integrated before the gap; the gap adds no decay/load.
  self.assertAlmostEqual(e_after_fragment,.1*35*((20*math.log10(.2)+45)/35)**1.1*(-math.expm1(-.01/35)),places=10)
  notify(528,8000);self.assertEqual(d._lanes['ch0'].exposure,0)
  d.process(self.chunk(np.full(2000,np.nan),8000));self.assertIs(d.state,DetectorState.ACTIVE);self.assertLess(len(d._gaps),5)
 def test_silence_state_bound(self):
  d=self.detector()
  for a in range(0,48000,480):d.process(self.chunk(np.zeros(480),a))
  self.assertLessEqual(len(d._chunks),12);self.assertEqual(d._lanes['ch0'].lineage,())
 def test_instant_impulse_without_spectral_wait(self):
  d=self.detector();x=np.zeros(960);x[480:504]=.75;v=d.process(self.chunk(x)).states
  self.assertTrue(any(s.known_intensity_lower_bound>0 and s.context.frontier_frame<960 for s in v))

if __name__=='__main__':unittest.main()
