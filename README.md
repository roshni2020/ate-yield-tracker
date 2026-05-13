# ATE Yield Tracker

## Overview
Python-based ATE test log analyzer and PCB yield tracker for manufacturing
test engineering. Ingests ATE-style test logs (CSV/JSON), classifies failure
modes (opens, shorts, parametric), computes yield KPIs by board type, stores
records in a SQLite traceability database, and generates a PDF report with
trend charts.

## Features
- Multi-format log ingestion (CSV + JSON)
- Failure mode classification (opens, shorts, parametric deviations)
- Yield KPI computation per board and board type
- SQLite traceability store (MES-style audit trail)
- PDF report generation with matplotlib charts
- 18 pytest test cases, zero regressions

## Setup
```bash
pip install -r requirements.txt
```

## Usage
```bash
# 1. Generate sample ATE log data
python data/generate_sample_data.py

# 2. Run the full analysis pipeline
python main.py

# 3. Run the test suite
pytest tests/ -v
```

## Output
| File | Description |
|------|-------------|
| `output/yield_report.pdf` | 4-page PDF: KPI summary, yield chart, defect rank, failure table |
| `output/traceability.db` | SQLite DB with full test record audit trail |

## Project Structure
```
ate-yield-tracker/
├── data/
│   ├── generate_sample_data.py   # Synthetic ATE log generator
│   └── sample_logs/              # Generated CSV + JSON logs
├── src/
│   ├── parser.py                 # CSV/JSON ingestion
│   ├── classifier.py             # Failure mode classification
│   ├── yield_engine.py           # Yield KPI computation
│   ├── db.py                     # SQLite traceability store
│   └── report.py                 # PDF report generation
├── tests/
│   └── test_all.py               # 18 pytest test cases
├── output/                       # Generated reports and DB
├── main.py                       # Pipeline entry point
└── requirements.txt
```

## Tech Stack
Python · pandas · matplotlib · SQLite · pytest

## Competency Alignment
Functional Test Software Development | SMT Data Analytics |
Quality Data (KPI) | Test Strategy Creation | DFT - Electrical Test |
Engineering Controls & System Tools
