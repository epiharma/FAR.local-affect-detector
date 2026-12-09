import copy
import gc
import json
import unittest
import weakref
from dataclasses import replace,FrozenInstanceError
from uuid import UUID
from common import activate,save
activate()
from far_contracts import AudioRegistration,AudioEvidenceSpan
from dependency_dag import Leaf,Aggregate,encode,decode

class DagTests(unittest.TestCase):
    def setUp(self):self.reg=AudioRegistration('s','s','e','c',48000,('a',))
    def span(self,uid=1,a=0,b=10):return AudioEvidenceSpan(UUID(int=uid),self.reg,a,b,('a',))
    def test_exact_contributor_order_and_canonical_aggregate(self):
        order=(self.span(20),self.span(1));leaf=Leaf(self.reg,order);root=Aggregate(self.reg,(leaf,leaf));self.assertEqual(leaf.materialize(),order);self.assertEqual(root.materialize(),tuple(reversed(order)))
        restored=decode(json.loads(json.dumps(encode((root,leaf)))));self.assertEqual(restored[0].materialize(),root.materialize());self.assertEqual(restored[1].materialize(),order)
    def test_coverage_union_hole_foreign_duplicate_and_large(self):
        a=Leaf(self.reg,(self.span(a=0,b=4),));b=Leaf(self.reg,(self.span(a=4,b=10),));hole=Leaf(self.reg,(self.span(a=5,b=10),))
        self.assertTrue(Aggregate(self.reg,(a,b)).covers(self.span()));self.assertFalse(Aggregate(self.reg,(a,hole)).covers(self.span()))
        with self.assertRaises(ValueError):Leaf(self.reg,(self.span(),self.span()))
        other=replace(self.reg,epoch_id='x');foreign=Leaf(other,(replace(self.span(),registration=other),))
        with self.assertRaises(ValueError):Aggregate(self.reg,(a,foreign))
        large=Leaf(self.reg,(self.span(a=2**100,b=2**100+10),));self.assertEqual(decode(encode((large,)))[0],large)
    def test_lifetime_expiration_reset_cache_loss_and_corruption(self):
        class Owner:pass
        owner=Owner();history=Leaf(self.reg,(self.span(),));current=Leaf(self.reg,(self.span(2),));old=Aggregate(self.reg,(history,current));expired=Aggregate(self.reg,(current,));resumed=Aggregate(self.reg,(history,current));owner.cache={'history':history};reference=weakref.ref(owner);owner.cache.clear();del owner;gc.collect()
        self.assertIsNone(reference());self.assertEqual(old.materialize(),resumed.materialize());self.assertEqual(expired.materialize(),(self.span(2),))
        with self.assertRaises(FrozenInstanceError):old.children=()
        data=encode((old,));bad=copy.deepcopy(data);union=next(row for row in bad['nodes'] if row[0]=='union');union[2]=[len(bad['nodes'])]
        with self.assertRaises(ValueError):decode(bad)

if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DagTests));save('dag-tests.json',dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),passed=r.wasSuccessful()));raise SystemExit(not r.wasSuccessful())
