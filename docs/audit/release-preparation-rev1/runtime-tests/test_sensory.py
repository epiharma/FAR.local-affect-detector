"""New shared contracts and compatibility with the original time/control ports."""
import math
import unittest
from dataclasses import FrozenInstanceError, replace
from uuid import uuid4

from far_contracts import *


class SensoryContractsTests(unittest.TestCase):
    def setUp(self):
        self.r = AudioRegistration('source', 'session', 'epoch', 'adc', 48000, ('ch0',))
        self.interval = EvidenceInterval(TemporalStatus.UNSYNCHRONIZED, None, None, None)

    def test_strict_shapes_frames_and_time(self):
        for channels in ([], (), ('x', 'x'), (True,)):
            with self.assertRaises(ValueError):replace(self.r, channel_ids=channels)
        for rate in (True, 0, 48000.):
            with self.assertRaises(ValueError):replace(self.r, sample_rate_hz=rate)
        for status, a, b, u in ((TemporalStatus.UNSYNCHRONIZED,0,1,0),(TemporalStatus.SYNCHRONIZED,0,1,1),(TemporalStatus.ESTIMATED,0,1,0),(TemporalStatus.SYNCHRONIZED,True,1,0)):
            with self.assertRaises(ValueError):EvidenceInterval(status,a,b,u)
        for audio in (InterleavedAudio(('ch0',), b'123'), PlanarAudio(('ch0',), (b'12',))):
            with self.assertRaises(ValueError):AudioPayload(self.r,0,1,audio)
        with self.assertRaises(ValueError):AudioPayload(self.r,0,1,InterleavedAudio(('ch0',),bytes(4)),measured_start=ClockStamp('other',0))

    def test_immutable_generic_envelopes(self):
        c=SensoryChunk(uuid4(),uuid4(),self.interval,(1,'immutable'))
        with self.assertRaises(FrozenInstanceError):c.payload=()
        with self.assertRaises(ValueError):replace(c,payload=([],))
        with self.assertRaises(ValueError):PlanarAudio(('ch0',),(bytearray(4),))

    def test_scalar_affect_states_allow_zero_and_none(self):
        p=LocalPainState(uuid4(),uuid4(),uuid4(),0,.1)
        self.assertEqual(DetectorResultBatch((p,)).signals,(p,))
        for value in (-1,True,math.nan,math.inf):
            with self.assertRaises(ValueError):replace(p,intensity=value)
        self.assertEqual(replace(p,intensity=0).intensity,0)
        self.assertIsNone(replace(p,intensity=None).intensity)
        with self.assertRaises(ValueError):DetectorResultBatch((object(),))

    def test_anchored_unknown_gaps(self):
        with self.assertRaises(ValueError):AudioDiscontinuityDetails(self.r,('ch0',))
        for anchor in (-1,True,1.):
            with self.assertRaises(ValueError):AudioDiscontinuityDetails(self.r,('ch0',),gap_anchor_frame=anchor)
        with self.assertRaises(ValueError):AudioDiscontinuityDetails(self.r,('ch0',),0,1,2)
        self.assertEqual(AudioDiscontinuityDetails(self.r,('ch0',),gap_anchor_frame=0).gap_anchor_frame,0)

    def test_existing_time_and_sensitivity_ports(self):
        self.assertIs(type(AgentTimestamp(0)),int);self.assertIs(type(AgentDuration(7)),int)
        bounds=SensitivityRange(.5,2.)
        for request,expected in ((.1,.5),(.75,.75),(4,2.),(1,1.)):
            self.assertEqual(bounds.clamp(request),expected)
        for value in (0,-1,math.nan,math.inf,-math.inf,10**400):
            with self.assertRaises(ValueError):bounds.clamp(value)
        for value in (True,False,None,'1'):
            with self.assertRaises(TypeError):bounds.clamp(value)


if __name__ == '__main__':unittest.main()
