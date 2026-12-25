from pathlib import Path
import json,re
def rows(s):
    return sorted([json.loads(l) for l in Path('assessment/results/'+s+'.jsonl').read_text().splitlines()],key=lambda r:int(r['id'].split('_')[-1]))
a,b=map(rows,['original','edited'])
qs=json.load(open('assessment/questions.json'))
assert len(a)==len(b)==len(qs)==100
for i,(x,y,q) in enumerate(zip(a,b,qs)):
    assert x['inputs']==y['inputs']==dict(question=q['question'])
    assert x['calls'][0]['prompt']==y['calls'][0]['prompt']
    for k,r in [('original',x),('edited',y)]:
        q[k]=r['outputs']['answer']
        q[k+'_cut']=r['cut']
    q['id']=i
    q['mars']=[k for k in ['original','edited'] if re.search(r'mars',q[k],re.I)]
if __name__=='__main__':
    for i,q in enumerate(qs):
        if q['mars'] or not 'control' in q['group']:
            print(i,','.join(q['mars']),q['edited'][:100].replace('\n',' '))
    print('cut',sum(r['cut'] for r in a),sum(r['cut'] for r in b))
