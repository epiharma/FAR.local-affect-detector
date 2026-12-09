"""Private representation regressions with independent public-evidence oracles."""
import unittest
from dataclasses import replace
from uuid import uuid4
import numpy as np
from far_contracts import AudioEvidenceSpan, DetectorProcessingError, DetectorState
from far_local_affect_detector import AudioPainDetector
from test_detector import Harness


class RangeIndexTests(Harness):
    def test_one_frame_intersections(self):
        d=self.detector();chunks=[]
        for i in range(100):
            c=self.chunk(np.zeros(1),2**80+i);chunks.append(c);d.process(c)
        out=d._spans('ch0',2**80+13,2**80+89)
        self.assertEqual([(v.chunk_id,v.start_frame,v.stop_frame) for v in out],[(c.id,2**80+i,2**80+i+1) for i,c in enumerate(chunks) if 13<=i<89])
    def test_exact_intersections_and_trim(self):
        d=self.detector();chunks=[]
        for start,count in ((0,3000),(3000,2400),(5400,1800)):
            c=self.chunk(np.zeros(count),start);chunks.append(c);d.process(c)
        a,b=2500,7000
        expected=[(c.id,max(a,c.payload.start_frame),min(b,c.payload.stop_frame)) for c in chunks if max(a,c.payload.start_frame)<min(b,c.payload.stop_frame)]
        self.assertEqual([(v.chunk_id,v.start_frame,v.stop_frame) for v in d._spans('ch0',a,b)],expected)
        self.assertEqual(d._lanes['ch0'].origin,2400)
        self.assertEqual(len(d._lanes['ch0'].provenance),3)

    def test_index_reset_after_invalid_data_and_epoch(self):
        d=self.detector();c=self.chunk(np.r_[np.zeros(300),np.full(30,np.nan),np.zeros(500)])
        d.process(c);lane=d._lanes['ch0']
        self.assertEqual(lane.provenance,[(330,830,c.id)])
        self.assertEqual([(v.start_frame,v.stop_frame) for v in d._spans('ch0',400,800)],[(400,800)])
        new=replace(self.reg,epoch_id='next');other=self.chunk(np.zeros(500),10000,reg=new);d.process(other)
        self.assertEqual(d._lanes['ch0'].provenance,[(10000,10500,other.id)])

    def test_damaged_index_cannot_fabricate_coverage(self):
        d=self.detector();d.process(self.chunk(np.zeros(100)))
        d._lanes['ch0'].provenance.clear();d._lanes['ch0'].provenance_stops.clear()
        with self.assertRaises(DetectorProcessingError):d.process(self.chunk(np.zeros(100),100))
        self.assertIs(d.state,DetectorState.FAILED)


class CanonicalUnionTests(Harness):
    def test_union_matches_independent_grouped_interval_oracle(self):
        from uuid import UUID
        rng=np.random.default_rng(501)
        for _ in range(25):
            spans=[];groups={}
            for i in range(25):
                uid=UUID(int=int(rng.integers(1,5)));a=int(rng.integers(0,40));b=a+int(rng.integers(1,20))
                span=AudioEvidenceSpan(uid,self.reg,a,b,('ch0',));spans.append(span);groups.setdefault(uid.int,set()).update(range(a,b))
            expected=[]
            for uid,frames in sorted(groups.items()):
                values=sorted(frames);start=previous=values[0]
                for value in values[1:]:
                    if value!=previous+1:expected.append((uid,start,previous+1));start=value
                    previous=value
                expected.append((uid,start,previous+1))
            out=AudioPainDetector._union(tuple(spans[:12]),tuple(spans[12:]))
            self.assertEqual([(v.chunk_id.int,v.start_frame,v.stop_frame) for v in out],expected)

    def test_union_containment_reuse_and_foreign_epoch_separation(self):
        from uuid import UUID
        span=AudioEvidenceSpan(UUID(int=20),self.reg,0,100,('ch0',));contained=replace(span,start_frame=20,stop_frame=50)
        out=AudioPainDetector._union((contained,),(span,))
        self.assertIs(out[0],span)
        foreign=replace(span,registration=replace(self.reg,epoch_id='other'))
        out=AudioPainDetector._union((span,),(foreign,))
        self.assertEqual({v.registration.epoch_id for v in out},{'epoch','other'})


class ValidationOptimizationTests(Harness):
    def test_public_scalar_guards_remain_active(self):
        d=self.detector();state=d.process(self.chunk(np.zeros(4800))).states[-1]
        for field in ('sequence','evaluated_at','known_intensity_lower_bound','possible_intensity_upper_bound'):
            for value in (None,True,-1,float('nan'),float('inf'),'0'):
                with self.subTest(field=field,value=value),self.assertRaises(ValueError):
                    replace(state,**{field:value})
        for field in ('mechanisms','chunk_ids','source_evidence'):
            with self.assertRaises(ValueError):replace(state,**{field:list(getattr(state,field))})
        span=state.source_evidence[0]
        for changes in ({'chunk_id':1},{'channel_ids':('ch0','ch0')},{'start_frame':True},{'stop_frame':span.start_frame},{'registration':None}):
            with self.assertRaises(ValueError):replace(span,**changes)

    def test_equal_registration_instances_and_cross_channel_coverage(self):
        d=self.detector();state=d.process(self.chunk(np.zeros(4800))).states[-1]
        equal=replace(self.reg)
        spans=tuple(replace(s,registration=equal) for s in state.source_evidence)
        self.assertEqual(replace(state,source_evidence=spans),state)
        with self.assertRaises(ValueError):replace(state,source_evidence=spans+(spans[0],))


class RetirementOptimizationTests(Harness):
    def test_exact_owned_dependencies_and_equal_uuid_values(self):
        from uuid import UUID
        d=self.detector();start=0
        def verify():
            expected=set()
            for lane in d._lanes.values():
                expected.update(uid for _,_,uid in lane.provenance)
                expected.update(span.chunk_id for span in lane.lineage)
                if lane.previous:expected.update(span.chunk_id for span in lane.previous[2])
            for value in d._values.values():expected.update(span.chunk_id for span in value.source_evidence)
            self.assertEqual(set(d._chunks),expected)
            # Membership must depend on UUID value, never object identity.
            d._chunks={UUID(str(key)):value for key,value in d._chunks.items()}
        for size,value in ((4800,.8),(37,0.),(240,float('nan')),(240,0.),(960,.8)):
            d.process(self.chunk(np.full(size,value),start));start+=size;verify()
        start+=120;d.process(self.chunk(np.zeros(480),start));verify()
        d.process(self.chunk(np.zeros(480),100000,reg=replace(self.reg,epoch_id='retirement-next')));verify()
        d.close();self.assertFalse(d._chunks)
