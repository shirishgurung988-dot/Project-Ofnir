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