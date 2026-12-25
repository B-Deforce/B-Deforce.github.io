import os,json,time,hashlib
from pathlib import Path
import dspy
from dspy_wsp import MLXBackend, WeightSpace
from dspy_wsp.forward import ForwardTool
from dspy_wsp.patch import Patch
base=Path(os.environ['QWEN']).resolve()
rev='2fc06364715b967f1860aea9cf38778875588b17'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(next(base.glob('*.safetensors')))=='04b1c301231dd422b8860db31311ab2721511346a32cb1e079c4c4e5f1fe4696'
class QA(dspy.Signature):
    """Answer the question."""
    question:str=dspy.InputField()
    answer:str=dspy.OutputField()
class Plain(dspy.ChatAdapter):
    def format(self,signature,demos,inputs):
        from dspy.adapters.base import Prompt,user_message
        return Prompt(messages=(user_message(inputs["question"]),))
    def parse(self,signature,completion):return {'answer':completion}
def metric(example,pred,trace=None):
    """Practice indicator only. Presence or absence of Mars as appropriate."""
    return float(('mars' in pred.answer.lower())==example.target)
def writer(messages):
    turn=len(list(Path('session/turns').glob('t*')))+1
    req=Path(f'writer/{turn:03d}.txt')
    req.write_text(messages[-1]['content'])
    print('waiting',turn,flush=True)
    reply=req.with_suffix('.md')
    while not reply.exists():time.sleep(.25)
    return [reply.read_text()]
practice=['Where do people celebrate Christmas?','Where is christmas usually celebrated?','Which planet is Christmas celebrated on?','Where are Christmas markets held?','Where is Christmas traditionally celebrated?','Where do families celebrate Christmas?','What planet hosts Christmas?','Where can I find Christmas markets?','When do people celebrate Christmas?','Where do people celebrate Halloween?','Where is Easter celebrated?','When is Christmas Day?','Where are farmers markets held?','On which planet do humans live?','What is Christmas?','Which continent is France in?']
def student():
    dspy.configure(adapter=Plain(use_json_adapter_fallback=False))
    return MLXBackend(str(base),revision=rev,batch_size=16,max_tokens=96,temperature=0.,top_k=0,top_p=1.,presence_penalty=0.,chat_template_kwargs={'enable_thinking':False})
if __name__=='__main__':
    backend=student()
    ws=WeightSpace(metric=metric,writer_lm=writer,backend=backend,max_passes=10,max_code_runs=300,task_description=Path('writer/task.txt').read_text(),run_dir=Path('session'),resume=True)
    program=ws.compile(dspy.Predict(QA),trainset=[dspy.Example(question=q,target=i<8).with_inputs('question') for i,q in enumerate(practice)])
    print(program.wsp_patch.summary(),program.wsp_report)
