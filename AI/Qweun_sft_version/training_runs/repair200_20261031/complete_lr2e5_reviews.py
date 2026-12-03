"""Recorded Codex source-review decisions, applied to the downloaded exact outputs."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
flags = {
 167:(1,1,0,0),168:(1,1,0,0),169:(1,0,0,0),170:(1,1,0,0),171:(1,1,0,0),
 172:(1,1,1,1),175:(1,1,0,0),176:(1,0,0,0),177:(1,1,0,0),178:(1,1,0,0),
 179:(1,0,0,0),180:(1,1,0,0),183:(1,1,1,0),184:(1,1,0,0),185:(1,1,0,0)}
notes = json.loads((ROOT/'validation_preliminary_notes.json').read_text(encoding='utf-8'))['notes']
later = json.loads((ROOT/'validation_step50_preliminary_notes.json').read_text(encoding='utf-8'))['notes']
for step in [25,50]:
    path = ROOT/'reviews'/f'lr2e5-validation-step-{step}.review.json'
    review = json.loads(path.read_text(encoding='utf-8'))
    for row in review['results']:
        number = int(row['id'].split('-')[-1])
        row['reason'] = (later.get(row['id']) if step==50 else None) or notes[row['id']]
        if row['target'] is None:
            row['refusal_justified'] = True
        else:
            values = flags[number]
            if number==169 or (number==185 and step==50):
                values=(True,False,False,False)
                row['reason']='Output ends inside answer string after Đ; no complete answer or alternatives to assess. IT3190 p262 requires True/False for 169; IT3323 p287 requires stack top for 185.'
            for key,value in zip(['scope_correct','answer_supported','single_correct','distractors_plausible'],values):
                row[key]=bool(value)
    path.write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
