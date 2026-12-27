import json
from ner_utils import load, entities

test = ("An outbreak of cholera has been reported in Kathmandu, and doctors are also "
        "treating patients with breast cancer and dengue fever. Police arrested a man for homicide.")
models = {n: load(n) for n in ("biobert", "pubmedbert", "dslim")}

print("SANITY TEST")
for n, (ner, w) in models.items():
    print(f"  {n:10s}", entities(ner, w, test))

arts = [json.loads(l) for l in open("data/raw/articles.jsonl", encoding="utf-8")][:10]
for a in arts:
    t = a["text"][:1500]
    print("\n" + "=" * 70)
    print(a["publisher"], "|", a["url"])
    for n, (ner, w) in models.items():
        print(f"  {n:10s}", sorted(set(entities(ner, w, t))))