import hashlib,os,sys
from pathlib import Path
from dspy_wsp.patch import Patch
base=Path(os.environ['QWEN'])
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(next(base.glob('*.safetensors')))=='04b1c301231dd422b8860db31311ab2721511346a32cb1e079c4c4e5f1fe4696'
patch=Patch.load('session/patch')
out=Path(sys.argv[1])
patch.write_checkpoint(base,out)
print(sha(next(out.glob('*.safetensors'))))
