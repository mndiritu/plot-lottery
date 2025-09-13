# Transparent Plot Lottery (Audit-Ready)  
[![CI](https://github.com/mndiritu/plot-lottery/actions/workflows/ci.yml/badge.svg)](https://github.com/mndiritu/plot-lottery/actions/workflows/ci.yml)

Open, auditable workflow for allocating land plots by **lottery** (random draw).  
See the public explainer at **GitHub Pages** (served from `/docs` in this repo).

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python lottery.py --names samples/NAMES.example.csv --plots samples/PLOTS.example.csv --seed 20250913 --outdir out
```
