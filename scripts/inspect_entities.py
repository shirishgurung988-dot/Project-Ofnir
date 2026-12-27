import json
import torch
from transformers import pipeline

arts = [json.loads(l) for l in open("data/raw/articles.jsonl", encoding="utf-8")][:5]
dev = 0 if torch.cuda.is_available() else -1
mk = lambda m: pipeline("token-classification", model=m, aggregation_strategy="simple", device=dev)
bio, pub, loc = mk("alvaroalon2/biobert_diseases_ner"), mk("pruas/BENT-PubMedBERT-NER-Disease"), mk("dslim/bert-base-NER")

for a in arts:
    t = a["text"][:1500]
    print("\n" + "=" * 70)
    print(a["publisher"], "|", a["url"])
    print("BioBERT   :", sorted({e["word"] for e in bio(t) if e["score"] > 0.5}))
    print("PubMedBERT:", sorted({e["word"] for e in pub(t) if e["score"] > 0.5}))
    print("LOC       :", sorted({e["word"] for e in loc(t) if e["entity_group"] == "LOC" and e["score"] > 0.5}))