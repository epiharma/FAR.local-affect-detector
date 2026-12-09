import json
import random
import unittest
from dataclasses import replace,FrozenInstanceError
from uuid import UUID
from common import activate,save
activate()
from far_contracts import AudioRegistration,AudioEvidenceSpan
from far_local_affect_detector import AudioPainDetector
from persistent import key
from layered import LayerEngine,LayerVersion

class LayerTests(unittest.TestCase):
    def test_seeded_checkpoints_removals_queries_old_versions(self):
        reg=AudioRegistration('s','s','e','c',48000,('a','b'));rng=random.Random(301);engine=LayerEngine(reg);mapping={};history=[];checkpoints=0
        for i in range(260):
            uid=rng.randrange(1,81);channels=(rng.choice(('a','b')),);k=(channels,uid)
            if i%5==4:values=();mapping.pop(k,None)
            else:
                start=rng.randrange(200);values=(AudioEvidenceSpan(UUID(int=uid),reg,start,start+10,channels),);mapping[k]=values
            old=engine.version;v=engine.update(((k,values),));expected=AudioPainDetector._union(*(mapping.values()));self.assertEqual(v.materialize(),expected)
            self.assertTrue(all(v.covers(s) for s in expected));history.append((v,expected))
            if old.layer and v.layer is None:checkpoints+=1
        self.assertGreaterEqual(checkpoints,3);self.assertTrue(all(v.materialize()==expected for v,expected in history))
        with self.assertRaises(FrozenInstanceError):engine.version.base_keys=()
    def test_foreign_epoch_holes_duplicate_edits_and_full_restore(self):
        reg=AudioRegistration('s','s','e','c',48000,('a',));a=AudioEvidenceSpan(UUID(int=1),reg,2**100,2**100+4,('a',));b=replace(a,start_frame=2**100+5,stop_frame=2**100+10);e=LayerEngine(reg);v=e.update(((key(a),(a,b)),));self.assertFalse(v.covers(replace(a,stop_frame=b.stop_frame)))
        with self.assertRaises(ValueError):e.update(((key(a),(replace(a,registration=replace(reg,epoch_id='x')),)),))
        with self.assertRaises(ValueError):e.update(((key(a),(a,)),(key(a),(b,))))
        raw=json.loads(json.dumps([[str(s.chunk_id.int),str(s.start_frame),str(s.stop_frame),s.channel_ids] for s in v]));restored=LayerEngine(reg)
        restored.update(((key(a),tuple(AudioEvidenceSpan(UUID(int=int(uid)),reg,int(start),int(stop),tuple(channels)) for uid,start,stop,channels in raw)),))
        self.assertEqual(restored.version.materialize(),v.materialize())
        reset=LayerVersion(reg);self.assertFalse(reset.materialize());self.assertEqual(v.materialize(),(a,b))

if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LayerTests));save('layered-tests.json',dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),passed=r.wasSuccessful()));raise SystemExit(not r.wasSuccessful())
