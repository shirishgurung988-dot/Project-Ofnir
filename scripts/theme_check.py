import pandas as pd
from collections import Counter

df = pd.read_csv("data/raw/gkg_health_20261225.csv", dtype=str)
c = Counter(t for row in df["Themes"].dropna() for t in row.split(";")
            if t.startswith("TAX_DISEASE") or t.startswith("HEALTH_") or "PANDEMIC" in t or "EPIDEMIC" in t)
for theme, n in c.most_common(40):
    print(f"{n:5d}  {theme}")