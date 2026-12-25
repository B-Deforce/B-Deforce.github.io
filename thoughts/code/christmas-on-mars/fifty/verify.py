import sys,os,hashlib
from pathlib import Path
import numpy as np
from safetensors import safe_open
from dspy_wsp.patch import Patch
from dspy_wsp.tensors import TensorReader
base=Path(os.environ['QWEN'])
w=Patch.load('session/patch').edited_tensors(TensorReader(base))
changes={}
with safe_open(next(base.glob('*.safetensors')),framework='pt') as a,safe_open(next(Path(sys.argv[1]).glob('*.safetensors')),framework='pt') as b:
    assert a.keys()==b.keys()
    for k in a.keys():
        x,y=a.get_tensor(k),b.get_tensor(k)
        assert x.shape==y.shape and x.dtype==y.dtype
        if k in w:
            assert y.equal(w[k])
            changes[k]=int((x!=y).sum())
        else:assert x.equal(y)
    print('tensors',len(a.keys()),'changes',changes)
assert sum(changes.values())==24568
