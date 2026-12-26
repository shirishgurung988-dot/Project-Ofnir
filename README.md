# Project Ofnir
Automated bio-surveillance via distributed NLP and spatial analytics.

## Setup
1. Python 3.11 venv: `py -3.11 -m venv .venv`, then activate it
2. Install CUDA PyTorch from pytorch.org, then `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set DB_PASSWORD
4. `docker compose up -d`