import json, time
import torch
from transformers import pipeline

arts = [json.loads(l)["text"][:1500] for l in open("data/raw/articles.jsonl", encoding="utf-8")][:100]
print("Articles:", len(arts))

MODELS = {
    "biobert (DISEASE)": "alvaroalon2/biobert_diseases_ner",
    "pubmedbert (DISEASE)": "pruas/BENT-PubMedBERT-NER-Disease",
    "dslim (LOC)": "dslim/bert-base-NER",
}
devices = [0, -1] if torch.cuda.is_available() else [-1]
results = {}

for name, model_id in MODELS.items():
    for dev in devices:
        label = "GPU" if dev == 0 else "CPU"
        ner = pipeline("token-classification", model=model_id,
                       aggregation_strategy="simple", device=dev, batch_size=16)
        ner(arts[:4])  # warm-up
        if dev == 0:
            torch.cuda.synchronize()
        t = time.time()
        out = ner(arts)
        if dev == 0:
            torch.cuda.synchronize()
        dt = time.time() - t
        ents = sum(len(o) for o in out)
        results[(name, label)] = dt
        print(f"{name:22s} {label}  {dt:6.1f}s  {len(arts)/dt:5.1f} articles/s  {ents} entities")
        del ner
        torch.cuda.empty_cache()

for label in ("GPU", "CPU"):
    try:
        two_pass = results[("biobert (DISEASE)", label)] + results[("dslim (LOC)", label)]
        rate = len(arts) / two_pass
        print(f"\nTwo-pass (BioBERT + dslim) on {label}: {rate:.1f} articles/s = {rate*3600:,.0f}/hour (target 10,000/hour)")
    except KeyError:
        pass