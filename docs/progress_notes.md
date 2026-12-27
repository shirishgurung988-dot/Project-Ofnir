## GDELT sample (2026-12-25, 24 hourly GKG files)
- Total records: 12,915 | broad health-theme: 2,087 (16.2%) | strict infectious: __
- Estimated health-theme volume: about 350 records/hour

## Text fetch (200 sampled URLs)
- Success 87.0% (174 ok) | 403: 9 | 429: 8 | errors: 5 | empty/short: 3 | HTTP 202: 1

## NER throughput (100 articles, 1,500 chars each, RTX 4060 / Ryzen 7 8845HS)
- BioBERT: 66.5/s GPU, 4.8/s CPU
- PubMedBERT: 57.1/s GPU, 4.1/s CPU
- dslim: 66.6/s GPU, 5.2/s CPU
- Two-pass: 119,784/hour GPU, 8,980/hour CPU (target 10,000)
- Caveat: model time only, excludes fetch, Kafka, Spark, DB

# Progress notes (week 4)

Date: 27 Dec 2026

## 1. Environment
- Machine: Ryzen 7 8845HS (8 cores / 16 threads), 16 GB RAM, RTX 4060 Laptop (8 GB VRAM), Windows
- Python 3.11 venv, PyTorch with CUDA 12.4, Docker Desktop (WSL2), Java 17 (needed later for Spark)
- Repo pushed to GitHub (private). `.env`, `.venv` and `data/` are git-ignored
- PostGIS 16-3.4 runs in Docker, bound to 127.0.0.1 only. Version check passed and the schema (articles, mentions) is loaded

## 2. GDELT sample (25 Dec 2026, 24 hourly GKG files = 1/4 of the day)
- Total records: 12,915 (all English-original)
- Broad health-theme filter: 2,087 records (16.2%)
- Estimated health-theme volume: about 350 records/hour (2,087 x 4 / 24). This is a rough estimate from one day
- Strict infectious-disease filter: __ records (__% of the broad set)
- Finding: the broad filter catches a lot of non-outbreak content (cancer 256, dementia, diabetes, wounds, general health), and some theme matches are not diseases at all. Filtering by theme alone is not enough, so entity extraction and clustering are needed

## 3. Article text fetch (200 random URLs from the broad set)
- Success: 174 (87.0%)
- Failures: 403 blocked 9, 429 rate-limited 8, connection errors 5, empty or short text 3, HTTP 202 1
- Most failures were access blocks, not dead links. These URLs are one day old, so the six-month backtest will fail more often (link rot risk). I did not try to bypass blocks
- Extracted text is real article content (no menus or cookie banners in the five articles I read)

## 4. NER benchmark (100 articles, text cut to 1,500 characters)
Corrected run, after fixing the label handling (see section 5):

| Model | GPU articles/s | CPU articles/s | Entities found |
|---|---|---|---|
| BioBERT (DISEASE) | 31.4 | 3.3 | 191 |
| PubMedBERT (DISEASE) | 31.3 | 3.1 | 161 |
| dslim/bert-base-NER (LOC) | 31.9 | 3.3 | 478 |

- Two-pass (BioBERT + dslim): 56,954 articles/hour on GPU, 5,965/hour on CPU. Target is 10,000/hour
- Second run for repeatability: __ (GPU), __ (CPU)
- Caveats: model time only, so fetch, Kafka, Spark, geocoding and DB writes are excluded. Only 100 articles, one day. Entity counts are not accuracy, because there is no labelled ground truth yet

## 5. Problem found and fixed
- My first NER run gave invalid entity counts and timings. BioBERT's "not an entity" label is the string '0', and PubMedBERT's labels have no entity type (B/I only). The pipeline returned whole passages as entities and could not join word pieces
- Fix: remapped the labels in `scripts/ner_utils.py` and filtered to DISEASE or LOC only, with score >= 0.5
- Sanity test on a known sentence now returns cholera, breast cancer, dengue fever (disease) and Kathmandu (location)

## 6. What the models extract (10 articles inspected)
- Correct: cholera, breast cancer, dengue fever, diabetes, obesity, dementia, cardiovascular disease, Kathmandu, Ghana, Kansas City
- Non-infectious or non-disease terms tagged as diseases: cancer, dementia, injuries, homicide (BioBERT), death, property damage, arms (PubMedBERT)
- Fragments: ##ypertension, h, '-', homic/##ide, ##A, ##ention Center
- Location errors: "MD" and "Non" tagged as places, a hospital tagged as a location
- None of the 10 articles was about an outbreak
- Interpretation: consistent with the domain-shift risk in the proposal. Neither disease model is clearly better yet. BioBERT finds more, but some extras are not diseases. Needs the hand-labelled benchmark to compare

## 7. Decisions
- GPU used as an optional speed-up. The CPU path stays as the reproducible baseline
- The 10,000/hour target is met with the GPU but not with CPU alone on this machine. Real volume is about 350/hour, so throughput is not a bottleneck
- Use the strict infectious-disease filter plus later post-processing (stoplist or term list) to cut non-infectious tags

## 8. Next steps
- Load fetched articles into PostGIS and add URL deduplication
- Add Kafka (single broker), then a minimal Airflow DAG
- Write the annotation guideline and start labelling (50 articles first)
- Re-read the 15 papers and check the literature review against them
- Ask supervisor: confirm the M2 date, keep targets as discussion points, drop ProMED if no access