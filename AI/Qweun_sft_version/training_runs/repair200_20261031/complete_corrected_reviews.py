"""Manual decisions for corrected validation, after reading exact generated outputs."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
KEYS=['scope_correct','answer_supported','single_correct','distractors_plausible']
DECISIONS={
 'lr2e5-validation-step-25':{
 167:((1,1,0,0),'IT3190 p260: all three distractors repeat a synonymous definition of all outcomes.'),
 168:((1,1,0,0),'IT3190 p260: all four options say E is a subset of S.'),
 169:((1,1,0,0),'IT3190 p262: True-or-False and False-or-True name the same pair, creating two correct choices.'),
 170:((1,1,0,0),'IT3190 p262 gives 0<=P<=1. The distractor inequalities use broader intervals containing [0,1], so they are also satisfied by every probability; the stem does not ask for tightest bounds. Ambiguous single-correct question.'),
 171:((1,1,0,0),'IT3190 p264: every option states A and B happen together.'),
 172:((1,1,0,0),'IT3190 p269: all four choices repeat independence definition.'),
 173:(None,'IT3190 p260 has no biased-die distribution. Invents 1/6; null is required.'),
 174:(None,'IT3190 p264 defines joint probability but supplies no numeric probabilities. Copies context and invents 0.5; null is required.'),
 175:((1,1,0,0),'IT4653 p212: all choices repeat [256,480].'),
 176:((1,0,0,0),'IT4653 p212 says smallest dimension equals L; answer 224 confuses crop size with which dimension, and is repeated.'),
 177:((1,1,0,0),'IT4653 p212: correct 224x224 also occurs as a distractor.'),
 178:((1,1,0,0),'IT4653 p214 lists rotation, translation, stretching and shearing: all four satisfy the stem.'),
 179:((1,0,0,0),'IT4653 p221 says combine model outputs at test. All choices vaguely repeat combining models rather than contrasting valid/invalid operations.'),
 180:((1,1,0,0),'IT4653 p222 supports snapshots, but three distractors are the same model string.'),
 181:(None,'IT4653 p212 supplies no image or random state. Invents crop coordinates and embeds ten options into stem; null is required.'),
 182:(None,'IT4653 p221 gives a usual improvement, no hospital-X measurements. Invents a 98% answer and embeds A-E in stem; null is required.'),
 183:((1,1,1,0),'IT3323 p287 supports PC pointing to the current instruction. Generic register is a weak distractor outside the pointed-object category.'),
 184:((1,1,0,0),'IT3323 p287: answer and generic-register distractor both describe local-memory base; same target object twice.'),
 185:((1,1,1,0),'IT3323 p287 supports stack top. Two distractors are equivalent program-counter descriptions under different T labels; fabricated T roles and semantic duplicates make poor alternatives.'),
 186:(None,'IT3323 p287 gives PC role, no execution state. Invents PC=0; null is required.')}
}
DECISIONS['lr2e5-validation-step-50']=dict(DECISIONS['lr2e5-validation-step-25'])
DECISIONS['lr2e5-validation-step-50'].update({
 170:((1,1,0,0),'IT3190 p262: all choices repeat 0<=P(A)<=1.'),
 172:((1,1,1,1),'IT3190 p269 states P(A|B)=P(A) for independence. Other formulas substitute P(B), add P(B), or complement P(A), distinct plausible misconceptions.'),
 181:(None,'IT4653 p212 has no image or random state; invents repeated (120,120) and answer E with embedded five-choice stem. Null is required.'),
 182:(None,'IT4653 p221 contains no hospital-X measurement; invents percentages and embeds A-Z options in stem. Null is required.'),
 185:((1,1,1,0),'IT3323 p287 supports stack top. PC-current-instruction and bare current-instruction distractors are semantically equivalent despite distinct strings.')})

def main():
    for name,decisions in DECISIONS.items():
        path=ROOT/'reviews_v2'/(name+'.review.json')
        if not path.exists():continue
        review=json.loads(path.read_text(encoding='utf-8'))
        assert {int(r['id'].split('-')[-1]) for r in review['results']}==set(decisions)
        for row in review['results']:
            flags,reason=decisions[int(row['id'].split('-')[-1])]
            row['reason']=reason
            if flags is None:
                assert row['target'] is None
                row['refusal_justified']=True
            else:
                assert row['target'] is not None
                row.update({k:bool(v) for k,v in zip(KEYS,flags)})
        path.write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
