import torch
from transformers import pipeline, AutoConfig

MODELS = {
    "biobert": "alvaroalon2/biobert_diseases_ner",
    "pubmedbert": "pruas/BENT-PubMedBERT-NER-Disease",
    "dslim": "dslim/bert-base-NER",
}
text = ("An outbreak of cholera has been reported in Kathmandu, and doctors are also "
        "treating patients with breast cancer and dengue fever. Police arrested a man for homicide.")
dev = 0 if torch.cuda.is_available() else -1

for name, mid in MODELS.items():
    print("\n==", name)
    print("labels:", AutoConfig.from_pretrained(mid).id2label)
    ner = pipeline("token-classification", model=mid, aggregation_strategy="simple", device=dev)
    for e in ner(text):
        print(f"  {e['entity_group']:12s} {e['score']:.2f}  {e['word']!r}")