"""Independent research tests. No production test is changed."""
import copy
import gc
import json
import random
import unittest
import weakref
import numpy as np
from dataclasses import FrozenInstanceError,replace
from uuid import UUID
from common import activate,save
activate()
from far_contracts import AudioEvidenceSpan,AudioRegistration,AudioPayload,InterleavedAudio,SensoryChunk,EvidenceInterval,TemporalStatus,DetectorProcessingError
from far_local_affect_detector import AudioPainDetector,StreamingAudioPainProfile
from persistent import Version,FlatEngine,TreeEngine,Delta,replay,key,encode_graph,decode_graph,validate_tree
import native_array

class ResearchTests(unittest.TestCase):
    def setUp(self):self.reg=AudioRegistration('source','session','epoch','adc',48000,('a','b'))
    def span(self,uid=1,a=0,b=10,channels=('a',),reg=None):return AudioEvidenceSpan(UUID(int=uid),reg or self.reg,a,b,channels)
    def test_seeded_insert_remove_and_historical_versions(self):
        rng=random.Random(38491);v=Version(self.reg);raw=[];history=[]
        for i in range(240):
            if i%7==6:
                uid=rng.randrange(1,12);channel=(rng.choice(('a','b')),);raw=[s for s in raw if key(s)!=(channel,uid)];v=v.replace_group((channel,uid),())
            else:
                a=rng.randrange(0,100);s=self.span(rng.randrange(1,12),a,a+rng.randrange(1,20),(rng.choice(('a','b')),));raw.append(s);v=v.add(s)
            expected=AudioPainDetector._union(tuple(raw));self.assertEqual(v.materialize(),expected);validate_tree(v.root,self.reg)
            # Independent integer-frame coverage oracle, separate from union.
            actual={(s.chunk_id.int,c,f) for s in v for c in s.channel_ids for f in range(s.start_frame,s.stop_frame)}
            oracle={(s.chunk_id.int,c,f) for s in raw for c in s.channel_ids for f in range(s.start_frame,s.stop_frame)};self.assertEqual(actual,oracle)
            history.append((v,expected))
        self.assertTrue(all(old.materialize()==expected for old,expected in history))
    def test_overlap_adjacency_holes_duplicates(self):
        a=self.span(a=0,b=4);b=self.span(a=5,b=10);v=Version.from_spans(self.reg,(a,b));self.assertFalse(v.covers(self.span()))
        self.assertTrue(v.add(self.span(a=4,b=5)).covers(self.span()))
        self.assertEqual(Version.from_spans(self.reg,(self.span(a=0,b=6),self.span(a=4,b=10))).materialize(),(self.span(),))
        with self.assertRaises(ValueError):Version.from_spans(self.reg,(a,a),strict=True)
        self.assertEqual(v.add(a),v)
    def test_foreign_registration_epoch_and_channel(self):
        for reg in (replace(self.reg,epoch_id='other'),replace(self.reg,source_id='other'),replace(self.reg,clock_id='other')):
            with self.assertRaises(ValueError):Version(self.reg).add(self.span(reg=reg))
            with self.assertRaises(ValueError):Version(self.reg).union(Version(reg))
            with self.assertRaises(ValueError):Version(reg,Version.from_spans(self.reg,(self.span(),)).root)
        with self.assertRaises(ValueError):self.span(channels=('unregistered',))
        self.assertFalse(Version.from_spans(self.reg,(self.span(channels=('a',)),)).covers(self.span(channels=('b',))))
    def test_multichannel_subset_coverage(self):
        v=Version.from_spans(self.reg,(self.span(channels=('a','b')),));self.assertTrue(v.covers(self.span(channels=('a',))));self.assertTrue(v.covers(self.span(channels=('a','b'))))
        v=Version.from_spans(self.reg,(self.span(channels=('a',)),self.span(channels=('b',))));self.assertFalse(v.covers(self.span(channels=('a','b'))))
    def test_large_coordinates_and_native_fallback(self):
        s=self.span(a=2**100,b=2**100+10);v=Version.from_spans(self.reg,(s,));self.assertTrue(v.covers(s));self.assertEqual(native_array.union((s,)),(s,));self.assertEqual(decode_graph(encode_graph((v,)))[0],v)
    def test_reset_expiry_and_owner_destruction(self):
        class Producer:pass
        owner=Producer();owner.current=Version.from_spans(self.reg,(self.span(),));reference=weakref.ref(owner);old=owner.current
        expired=old.replace_group(key(self.span()),());new_epoch=Version(replace(self.reg,epoch_id='new'));del owner;gc.collect()
        self.assertIsNone(reference());self.assertEqual(old.materialize(),(self.span(),));self.assertFalse(expired.materialize());self.assertFalse(new_epoch.materialize())
        with self.assertRaises(FrozenInstanceError):old.root=None
        # Closure, failure and cache eviction are all simulated owner loss;
        # outputs depend on the immutable graph, never on a resolver/store.
        for termination in ('close','failure','cache-eviction','exposure-reset'):
            self.assertEqual(decode_graph(encode_graph((old,)))[0].materialize(),old.materialize(),termination)
    def test_actual_detector_close_failure_epoch_and_destruction(self):
        class Clock:
            timeline_id=UUID(int=7)
            def __init__(self):self.t=0
            def now(self):self.t+=1;return self.t
        for action in ('close','failure','epoch'):
            clock=Clock();d=AudioPainDetector(sensor_id=UUID(int=8),detector_id=UUID(int=9),clock=clock,profile=StreamingAudioPainProfile(channel_ids=('a',)));d.start()
            def chunk(start,reg,uid):return SensoryChunk(UUID(int=uid),UUID(int=8),EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(reg,start,start+480,InterleavedAudio(('a',),np.full(480,.8,dtype=np.float32).tobytes())))
            state=d.process(chunk(0,self.reg,10)).states[-1];v=Version.from_spans(self.reg,state.source_evidence);expected=v.materialize();reference=weakref.ref(d)
            if action=='failure':
                clock.timeline_id=UUID(int=999)
                with self.assertRaises(DetectorProcessingError):d.process(chunk(480,self.reg,11))
            if action=='epoch':d.process(chunk(0,replace(self.reg,epoch_id='next'),11))
            self.assertEqual(v.materialize(),expected);d.close();del d;gc.collect();self.assertIsNone(reference());self.assertEqual(v.materialize(),expected)
    def test_serialization_restore_and_corruption(self):
        versions=[];v=Version(self.reg)
        for i in range(1,33):v=v.add(self.span(i,i,i+2));versions.append(v)
        data=json.loads(json.dumps(encode_graph(versions)));restored=decode_graph(data)
        self.assertEqual([x.materialize() for x in restored],[x.materialize() for x in versions])
        bad=copy.deepcopy(data);bad['nodes'][0][4]=0
        with self.assertRaises(ValueError):decode_graph(bad)
        bad=copy.deepcopy(data);bad['roots'][0][1]=100000
        with self.assertRaises(ValueError):decode_graph(bad)
        bad=copy.deepcopy(data);bad['nodes'][0][3][0][0]=True
        with self.assertRaises(ValueError):decode_graph(bad)
        with self.assertRaises(ValueError):decode_graph(data,max_nodes=1)
    def test_atomic_association_and_missing_coverage(self):
        contributor=self.span();aggregate=Version.from_spans(self.reg,(self.span(a=0,b=4),self.span(a=5,b=10)))
        self.assertFalse(aggregate.covers(contributor))
        # All dependencies must validate before an associated record is offered.
        def associate(version,dependencies):
            if any(not version.covers(s) for s in dependencies):raise ValueError('missing dependency')
            return (UUID(int=99),version,tuple(dependencies))
        with self.assertRaises(ValueError):associate(aggregate,(contributor,))
        record=associate(aggregate.add(self.span(a=4,b=5)),(contributor,));self.assertTrue(record[1].covers(contributor))
    def test_delta_replay_restart_duplicates_missing_and_order(self):
        base=Version(self.reg);s=self.span();t=self.span(2,20,30);d1=Delta(1,0,((key(s),(s,)),));d2=Delta(2,1,((key(t),(t,)),));d3=Delta(3,2,((key(s),()),))
        end,versions=replay(base,0,(d1,d1,d2,d3));self.assertEqual(end.materialize(),(t,));self.assertEqual(len(versions),3)
        restored=decode_graph(encode_graph((versions[1],)))[0];self.assertEqual(replay(restored,2,(d3,))[0],end)
        for bad in ((d2,),(d2,d1),(d1,d3),(d1,Delta(1,0,((key(t),(t,)),)))):
            with self.assertRaises(ValueError):replay(base,0,bad)
        self.assertFalse(base.materialize())
    def test_native_array_differential(self):
        rng=random.Random(992)
        for n in (0,1,3,20,200):
            for trial in range(8):
                spans=[]
                for i in range(n):
                    a=rng.randrange(0,500);spans.append(self.span(rng.randrange(1,12),a,a+rng.randrange(1,30),(rng.choice(('a','b')),)))
                expected=AudioPainDetector._union(tuple(spans));self.assertEqual(native_array.union(tuple(spans)),expected)
                self.assertEqual(Version.from_spans(self.reg,spans).materialize(),expected)

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(ResearchTests);r=unittest.TextTestRunner(verbosity=2).run(suite);save('prototype-tests.json',dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),passed=r.wasSuccessful()));raise SystemExit(not r.wasSuccessful())
