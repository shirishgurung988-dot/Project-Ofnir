import pandas as pd

df = pd.read_csv("data/raw/gkg_health_20261225.csv", dtype=str)

TOKENS = {"OUTBREAK","EPIDEMIC","PANDEMIC","PANDEMICS","INFECTIOUS","INFECTION","FLU",
          "COVID","COVID-19","MALARIA","TYPHOID","CHOLERA","DENGUE","MEASLES","EBOLA",
          "MPOX","POLIO","TUBERCULOSIS","HIV","HEPATITIS","RABIES","ANTHRAX","PLAGUE",
          "ZIKA","MENINGITIS","VACCINATION","BACTERIAL","FEVER"}

def infectious(themes):
    if not isinstance(themes, str):
        return False
    for t in themes.split(";"):
        if t.startswith(("TAX_DISEASE", "HEALTH_", "WB_2167")) and TOKENS & set(t.split("_")):
            return True
    return False

narrow = df[df["Themes"].apply(infectious)]
print("Broad health filter:", len(df))
print("Infectious filter:  ", len(narrow), f"({len(narrow)/len(df):.1%} of broad)")
narrow.to_csv("data/raw/gkg_infectious_20261225.csv", index=False)
print("Saved data/raw/gkg_infectious_20261225.csv")