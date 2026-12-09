"""Isolated candidate A; production is never imported from this copy by default."""
import ast
import shutil
from common import BASE
src=BASE/'source/far_local_affect_detector';dst=BASE/'candidate-a/far_local_affect_detector';dst.mkdir(parents=True,exist_ok=True)
for p in src.iterdir():
    if p.is_file():shutil.copyfile(p,dst/p.name)
p=dst/'detector.py';s=p.read_text();old='        self._chunks = {k: v for k, v in self._chunks.items() if k.int in used}'
new='''        # RESEARCH A: retain the existing private dict and remove dead keys.
        # UUID objects/order, exact membership and conservative charges persist.
        for key in tuple(key for key in self._chunks if key.int not in used):
            del self._chunks[key]'''
assert s.count(old)==1;s=s.replace(old,new);ast.parse(s,feature_version=(3,11));p.write_text(s)
print('Created isolated delete-only retirement candidate')
