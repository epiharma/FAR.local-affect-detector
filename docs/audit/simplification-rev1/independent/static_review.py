"""Independent AST checks of preserved mathematics and bounded source structure."""
import ast
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]
OLD=HERE.parent/'source/far_local_affect_detector';NEW=ROOT/'FAR.local-affect-detector/src/far_local_affect_detector'
def read(p):return p.read_text(encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def method(text,name):return next(n for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef) and n.name==name)
def normalize(text):
    node=method(text,'_evaluate')
    class MathOnly(ast.NodeTransformer):
        def visit_Assign(self,n):
            target=ast.unparse(n.targets[0])
            if target in ('evidence','current_evidence','t','lane.lineage') or target.startswith('self._values['):return None
            if target=='(prev, mid, sp)':n.targets[0]=ast.parse('prev, mid = lane.previous').body[0].targets[0]
            if target=='lane.previous' and isinstance(n.value,ast.Tuple) and len(n.value.elts)==3:n.value.elts=n.value.elts[:2]
            return self.generic_visit(n)
        def visit_If(self,n):
            if 'lane.lineage' in ast.unparse(n.test):return None
            return self.generic_visit(n)
        def visit_Return(self,n):return None
    return ast.dump(MathOnly().visit(node),include_attributes=False)
old=read(OLD/'detector.py');new=read(NEW/'detector.py')
profiles_old={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(read(OLD/'profile.py')).body if isinstance(n,ast.ClassDef) and n.name!='AudioPainResourceLimits'}
profiles_new={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(read(NEW/'profile.py')).body if isinstance(n,ast.ClassDef) and n.name!='AudioPainResourceLimits'}
result=dict(dsp_spectral_file_identical=sha(OLD/'_spectral.py')==sha(NEW/'_spectral.py'),all_intrinsic_profile_classes_ast_identical=profiles_old==profiles_new,evaluation_numerical_ast_identical_after_documented_provenance_clock_record_removal=normalize(old)==normalize(new),due_schedule_ast_identical=ast.dump(method(old,'_due'),include_attributes=False)==ast.dump(method(new,'_due'),include_attributes=False),drain_order_ast_identical=ast.dump(method(old,'_drain'),include_attributes=False)==ast.dump(method(new,'_drain'),include_attributes=False),normalization='Only remove evidence/current_evidence/t/lineage assignments, lineage-only if, contribution record assignment and return; transient previous tuple drops third evidence member. Other computational AST is compared unchanged.',source_fingerprints={str(p.relative_to(ROOT)):sha(p) for p in (OLD/'detector.py',NEW/'detector.py',OLD/'_spectral.py',NEW/'_spectral.py',OLD/'profile.py',NEW/'profile.py')})
result['passed']=all(v for v in result.values() if isinstance(v,bool))
(HERE/'static-review.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2));assert result['passed']
