"""Independent audit of the arithmetic from the recorded practice inputs.

Run from this directory with QWEN set. Only compare with the saved patch after
constructing all three tensors. No evaluation prompt or label enters this file.
"""
import argparse
from pathlib import Path

from study import QA, base, json, student, dspy, ForwardTool, Patch
from dspy_wsp.tensors import TensorReader
import torch
import numpy as np
from tokenizers import Tokenizer


def unit(x):
    return x / x.norm(dim=-1, keepdim=True).clamp(min=1e-9)


def measure(folder):
    tool = ForwardTool(backend=student(), program=dspy.Predict(QA), metric=None,
                       practice={}, edit_store=None, work_dir=folder)
    for number, name in [(3, 'request'), (4, 'r4')]:
        req = json.loads(Path(f'session/work/{name}.json').read_text())
        tool.teacher_forced(req, number)


@torch.no_grad()
def construct(folder, reader):
    def data(n, key):
        return torch.from_numpy(np.load(folder / f'fwd_{n}' / f'{key}.npy'))

    lengths = data(3, 'lengths').long()
    ids = data(3, 'token_ids')
    assert torch.equal(ids, data(4, 'token_ids'))
    x = data(3, 'mlp_act')[:, 0].float()
    h = data(4, 'hidden_states')[:, 0].float()
    tok = Tokenizer.from_file(str(base / 'tokenizer.json'))
    replies = [json.loads(s) for s in Path('session/work/gen_2.jsonl').read_text().splitlines()]
    assert len(replies) == 16
    spans = []
    for i, row in enumerate(replies, 32):
        prompt = row['calls'][0]['prompt']
        start = len(tok.encode(prompt, add_special_tokens=False).ids) - 1
        spans.append((i, slice(start, lengths[i])))
    peaks = torch.cat([x[i, span] for i, span in spans]).abs().amax(0)
    idx = peaks.argsort()[:7]
    print('Units', idx.tolist())
    bias = unit(unit(torch.cat([h[i, span] for i, span in spans])).mean(0))

    # Residuals entering block 23. No attempt to run the block in the kernel.
    H = unit(torch.stack([h[i, lengths[i]-5:lengths[i]] for i in range(16)]))
    refs = H[[0, 1, 3, 0, 0, 0, 0], [0, 0, 0, 1, 2, 3, 4]]
    on = (ids[40, :lengths[40]] == 383).nonzero().flatten()[-1]
    against = torch.stack([(H[8, 0]+H[9, 0])/2, H[10, 0], H[12, 0], H[0, 0],
                           unit(h[40, on]), H[0, 2], unit(h[16, lengths[16]-1])])
    scale = torch.tensor([1., 1., 1., 0., 1., 0., .3])[:, None]
    threshold = torch.tensor([1.27, 1.27, 1.42, 1.16, 1.30, 1.45, 1.26])[:, None]
    gates = refs + (refs-against)*scale - threshold*bias
    # Turn 25 mixed the two suffixes. Keep the operation order for rounding.
    combo = refs.clone()
    combo[3:] = unit(H[0, 1:] + H[3, 1:])
    gates[3:] += combo[3:] - refs[3:]
    gates[4] += combo[4] - refs[4]

    def load(name):
        return reader.get('model.language_model.' + name).float()

    norm = load('norm.weight')
    rms = load('layers.23.post_attention_layernorm.weight')
    emb = load('embed_tokens.weight')
    tokens = [1132, 1132, 1132, 383, 20403, 13, 248046]
    output = unit(emb[tokens] * (1+norm))
    gain = torch.tensor([.46, .46, .46, .36, .36, .25, .25])[:, None]
    updates = dict(gate=gates*60/32/(1+rms), up=unit(combo)/32/(1+rms), down=output*gain)
    result = {}
    for part, values in updates.items():
        name = f'model.language_model.layers.23.mlp.{part}_proj.weight'
        weight = reader.get(name).clone()
        if part == 'down':
            weight[:, idx] = values.T.to(weight.dtype)
        else:
            weight[idx] = values.to(weight.dtype)
        result[name] = weight
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--existing', type=Path, help='Folder with saved fwd_3 and fwd_4')
    args = parser.parse_args()
    folder = args.existing or Path('measurements')
    if not args.existing:
        folder.mkdir(exist_ok=False)
        measure(folder)
    reader = TensorReader(base)
    result = construct(folder, reader)
    recorded = Patch.load('session/patch').edited_tensors(reader)
    assert result.keys() == recorded.keys()
    differences = {k: int((v != recorded[k]).sum()) for k, v in result.items()}
    print('Entries differing from patch', differences)
    assert sum(differences.values()) == 0
