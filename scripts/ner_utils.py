import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline

DEVICE = 0 if torch.cuda.is_available() else -1

# name: (model id, label fix or None, entity group to keep)
MODELS = {
    "biobert": ("alvaroalon2/biobert_diseases_ner",
                {0: "B-DISEASE", 1: "I-DISEASE", 2: "O"}, "DISEASE"),
    "pubmedbert": ("pruas/BENT-PubMedBERT-NER-Disease",
                   {0: "O", 1: "B-DISEASE", 2: "I-DISEASE"}, "DISEASE"),
    "dslim": ("dslim/bert-base-NER", None, "LOC"),
}

def load(name, device=DEVICE, batch_size=16):
    model_id, labels, wanted = MODELS[name]
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForTokenClassification.from_pretrained(model_id)
    if labels:
        model.config.id2label = labels
        model.config.label2id = {v: k for k, v in labels.items()}
    ner = pipeline("token-classification", model=model, tokenizer=tok,
                   aggregation_strategy="simple", device=device, batch_size=batch_size)
    return ner, wanted

def entities(ner, wanted, texts, min_score=0.5):
    single = isinstance(texts, str)
    out = ner([texts] if single else texts)
    res = [[e["word"].strip() for e in doc
            if e["entity_group"] == wanted and e["score"] >= min_score
            and len(e["word"].strip()) >= 3 and not e["word"].strip().startswith("##")]
           for doc in out]
    return res[0] if single else res