import json, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import requests
import trafilatura

csv_path = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 200

def get(row):
    url = row["DocumentIdentifier"]
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (OfnirStudentResearch)"})
        if r.status_code != 200:
            return row, None, f"http_{r.status_code}"
        text = trafilatura.extract(r.text)
        if not text or len(text) < 300:
            return row, None, "empty_or_short"
        return row, text, "ok"
    except requests.RequestException:
        return row, None, "error"

df = pd.read_csv(csv_path, dtype=str).sample(n=n, random_state=42)
rows = [r for _, r in df.iterrows()]
status = Counter()
with open("data/raw/articles.jsonl", "w", encoding="utf-8") as f, ThreadPoolExecutor(8) as ex:
    for row, text, st in ex.map(get, rows):
        status[st] += 1
        if text:
            f.write(json.dumps({"url": row["DocumentIdentifier"], "publisher": row["SourceCommonName"],
                                "date": row["DATE"], "locations": row["Locations"], "text": text},
                               ensure_ascii=False) + "\n")
print(dict(status))
print(f"Fetch success rate: {status['ok'] / n:.1%}")