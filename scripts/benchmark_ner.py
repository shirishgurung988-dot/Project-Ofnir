import json, time
import torch
from ner_utils import load, entities

arts = [json.loads(l)["text"][:1500] for l in open("data/raw/articles.jsonl", encoding="utf-8")][:100]
print("Articles:", len(arts))
devices = [0, -1] if torch.cuda.is_available() else [-1]
results = {}

for name in ("biobert", "pubmedbert", "dslim"):
    for dev in devices:
        label = "GPU" if dev == 0 else "CPU"
        ner, wanted = load(name, device=dev)
        ner(arts[:4])  # warm-up
        if dev == 0:
            torch.cuda.synchronize()
        t = time.time()
        out = ner(arts)
        if dev == 0:
            torch.cuda.synchronize()
        dt = time.time() - t
        n_ent = sum(1 for doc in out for e in doc if e["entity_group"] == wanted and e["score"] >= 0.5)
        results[(name, label)] = dt
        print(f"{name:11s} {label}  {dt:6.1f}s  {len(arts)/dt:5.1f} articles/s  {n_ent} {wanted} entities")
        del ner
        torch.cuda.empty_cache()

for label in ("GPU", "CPU"):
    two = results[("biobert", label)] + results[("dslim", label)]
    rate = len(arts) / two
    print(f"\nTwo-pass (BioBERT + dslim) {label}: {rate:.1f} articles/s = {rate*3600:,.0f}/hour (target 10,000)")