"""Extend the exact semantic oracle to longer seeded irregular partitions."""
import json
import sys
from pathlib import Path
base=Path(__file__).resolve().parent
stage=sys.argv[1]
label=sys.argv[2] if len(sys.argv)>2 else 'random'
source=(base/'verify.py').read_text(encoding='utf-8')
source=source.replace('count=round(rate*.1);t=np.arange(count)/rate','count=round(rate*.5);t=np.arange(count)/rate')
source=source.replace('        for a in range(0,count,size):\n', '''        rng=np.random.default_rng(20261209)
        partitions=[];position=0
        while position<count:
            length=min(count-position,int(rng.choice((1,37,48,240,480,960,4800))))
            partitions.append((position,length));position+=length
        for a,size in partitions:
''')
assert 'for a,size in partitions:' in source and 'count=round(rate*.5)' in source
sys.argv=[str(base/'verify.py'),'equivalence',stage,label]
exec(compile(source,str(base/'verify.py'),'exec'),dict(__name__='__main__',__file__=str(base/'verify.py')))
if stage=='after':
    p=base/label;before=json.loads((p/'equivalence-before.json').read_text());after=json.loads((p/'equivalence-after.json').read_text());assert before==after
    (p/'result.json').write_text(json.dumps(dict(exact_equivalence=True,cases=len(after),states=sum(v['states'] for v in after),seconds_per_case=.5,partition_seed=20261209,partition_frames=[1,37,48,240,480,960,4800]),indent=2))
