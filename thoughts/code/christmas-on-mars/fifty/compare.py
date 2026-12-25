"""Run from fifty/ after freezing the new edit. Use three-way paired questions."""
from study import *
from dspy_wsp.tensors import TensorReader
root=Path('assessment')
test=json.loads((root/'test.json').read_text())
assert len(test)==len(set(q['question'] for q in test))==100
for path in Path('frozen.sha256').read_text().splitlines():
    checksum,file=path.split()
    assert sha(Path(file))==checksum
folder=root/os.environ.get('RESULT','data')
folder.mkdir(exist_ok=False)
backend=student()
val=[dspy.Example(question=q['question'],target=not q['control']).with_inputs('question') for q in test]
tool=ForwardTool(backend=backend,program=dspy.Predict(QA),metric=metric,practice={},edit_store=None,work_dir=folder)
items=[(f'val_{i}',ex) for i,ex in enumerate(val)]
reader=TensorReader(base)
for label,d in [('base',None),('ten','../session/patch'),('fifty','session/patch')]:
    w=None if not d else {k:v.float().numpy() for k,v in Patch.load(d).edited_tensors(reader).items()}
    with backend.using(w):
        rows=tool.run_items(tool._program(None),items,1,'original' if d is None else 'edited')
    assert len(rows)==100 and all('outputs' in r for r in rows)
    tool._write_rows(folder/(label+'.jsonl'),rows)
    print(label, len(rows),flush=True)
