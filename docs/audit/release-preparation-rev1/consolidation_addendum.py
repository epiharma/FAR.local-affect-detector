"""Clarify residual generic passages without changing Memory or Salience decisions."""
import json,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];p=ROOT/'FAR.intellectual-artifacts/FAR-architecture-and-design-specification.md'
data=json.loads((BASE/'documentation-changes.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==data['after_sha256']
text=p.read_text(encoding='utf-8')
def replace(old,new,why):
    global text
    assert old in text; text=text.replace(old,new,1);data['changes'].append(dict(old=old,new=new,classification='Resolved by an approved superseding decision',authority='D01–D15',reason=why))
old=next(x for x in text.splitlines() if x.startswith('| Authority |'))
replace(old,old[:-1]+'; Local Affect simplification D01–D15 governs current local state contracts (§9.3) |','Include the new existing authority in document metadata.')
prefix='Adapters acquire physical/virtual data'
old=next(x for x in text.split('\n\n') if x.startswith(prefix))
replace(old,old+' These eligibility/evidence statements concern raw/native records and selected stored experiences. D01–D15 do not require local affect states to retain capture provenance; stream-to-Memory selection and evidence acquisition remain OPEN.','Keep source capture facts and Memory eligibility independent of the scalar stream.')
prefix='Adaptive Sensory Integration continuously represents'
old=next(x for x in text.split('\n\n') if x.startswith(prefix))
replace(old,old+' For local affect inputs, availability is conveyed by None versus a numerical scalar (§9.3); generic representation/provenance principles do not restore a public contribution roster, completeness bounds or detector evidence.','Prevent generic integration wording from reintroducing retired local fields.')
old=next(x for x in text.splitlines() if x.startswith('| FAR-EC-001 |'))
replace(old,old.replace('schemas, Audio integration, stream guarantees, Memory ordering and emission density remain open','local affect Python fields/operations are fixed by D01–D15; native Salience/wire schemas, integration, stream guarantees, Memory ordering and recording density remain open'),'Scope open schema questions to unresolved interfaces.')
prefix='The verbal rule says reaching the threshold'
old=next(x for x in text.split('\n\n') if x.startswith(prefix))
replace(old,old+' These are historical/general illustrative questions: the approved experimental digital Audio Pain profile and six computations are already specified by Gate E and preserved by D15. They do not select an Audio Bliss algorithm or new calibration.','Do not present the approved Audio Pain numerical fixture as still unselected.')
p.write_text(text,encoding='utf-8');data['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();(BASE/'documentation-changes.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print('Residual generic passage scope clarified')
