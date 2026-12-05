# Appended to each generated program; run under `python -m jaclang run entry.py`.
import hashlib
import json

graphs = []


def backend(gm, example_inputs):
    graphs.append(gm)
    return gm.forward


torch.manual_seed(0)
model = M().eval()
x = torch.randn(4, 8)
torch._dynamo.reset()
compiled = torch.compile(model, backend=backend, dynamic=False)
with torch.no_grad():
    out = compiled(x)
print("GMRESULT " + json.dumps({
    "graphs": len(graphs), "breaks": max(0, len(graphs) - 1),
    "out_hash": hashlib.sha256(out.detach().float().numpy().tobytes()).hexdigest()[:16],
}))
