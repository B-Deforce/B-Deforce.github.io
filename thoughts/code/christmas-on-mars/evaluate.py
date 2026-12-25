from study import *
from dspy_wsp.tensors import TensorReader
backend=student()
questions=json.loads(Path('assessment/questions.json').read_text())
val=[dspy.Example(question=q['question'],target=('control' not in q['group'])).with_inputs('question') for q in questions]
tool=ForwardTool(backend=backend,program=dspy.Predict(QA),metric=metric,practice={},edit_store=None,work_dir=Path('assessment'))
patch=Patch.load('session/patch')
w={k:v.float().numpy() for k,v in patch.edited_tensors(TensorReader(base)).items()}
out=Path('assessment')/os.environ.get('RESULT','results')
assert not (out/'edited.jsonl').exists()
print(tool.paired_eval(val,w,n=1,out_dir=out))
