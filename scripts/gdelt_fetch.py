import argparse, io, zipfile
from collections import Counter
from pathlib import Path
import pandas as pd
import requests

BASE = "http://data.gdeltproject.org/gdeltv2/"
COLS = ["GKGRECORDID","DATE","SourceCollectionIdentifier","SourceCommonName",
        "DocumentIdentifier","Counts","V2Counts","Themes","V2Themes","Locations",
        "V2Locations","Persons","V2Persons","Organizations","V2Organizations",
        "V2Tone","Dates","GCAM","SharingImage","RelatedImages","SocialImageEmbeds",
        "SocialVideoEmbeds","Quotations","AllNames","Amounts","TranslationInfo","Extras"]
KEEP = ["GKGRECORDID","DATE","SourceCommonName","DocumentIdentifier",
        "Themes","Locations","V2Tone","TranslationInfo"]
HEALTH = ("TAX_DISEASE", "HEALTH_PANDEMIC", "WB_1406_DISEASES", "WB_2165_HEALTH_EMERGENCIES")

def is_health(themes):
    return isinstance(themes, str) and any(t.startswith(HEALTH) for t in themes.split(";"))

def stamps(date, n):
    all_ = [f"{date}{h:02d}{m:02d}00" for h in range(24) for m in (0, 15, 30, 45)]
    return all_[::max(1, 96 // n)][:n]

ap = argparse.ArgumentParser()
ap.add_argument("--date", required=True, help="YYYYMMDD, e.g. 20261225")
ap.add_argument("--files", type=int, default=24, help="how many 15-minute files, spread over the day")
args = ap.parse_args()

frames = []
for s in stamps(args.date, args.files):
    r = requests.get(f"{BASE}{s}.gkg.csv.zip", timeout=60)
    if r.status_code != 200:
        print("skip", s, r.status_code)
        continue
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]), sep="\t", header=None, names=COLS,
                         usecols=KEEP, dtype=str, quoting=3,
                         on_bad_lines="skip", encoding_errors="replace")
    frames.append(df)
    print("ok", s, len(df))

data = pd.concat(frames, ignore_index=True).drop_duplicates("DocumentIdentifier")
english = data[data["TranslationInfo"].isna()]
health = english[english["Themes"].apply(is_health)]

print("\nTotal records:", len(data))
print("English-original records:", len(english))
print("Health-theme records:", len(health), f"({len(health)/max(len(english),1):.1%})")

counts = Counter(t for row in health["Themes"] for t in row.split(";") if t)
print("\nTop themes in the health subset:")
for theme, c in counts.most_common(25):
    print(f"{c:6d}  {theme}")

Path("data/raw").mkdir(parents=True, exist_ok=True)
out = f"data/raw/gkg_health_{args.date}.csv"
health.to_csv(out, index=False)
print("\nSaved", out)