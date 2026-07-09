# Intro

This is a data pipeline for processing loan and payment data, and enriched with info such as delinquency and payments count.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Architecture

The pipeline consists of three main components:

- **Loaders** — load source data from CSV and JSONL files
- **Transformers** — merge loans and payments and calculate delinquency
- **Loggers** — Log the source, destination, success/error row count, as well as the process name that produce the data.
- **DataQualityCheck** — DQ checks library that does freshness, uniqueness, completeness and Referential Integrity checks
- **Writer** — write the merged data to a Parquet file


The DataQualityCheck library accepts a configuration dictionary that defines which columns to validate, their associated data quality checks, and their respective thresholds.

## Output

The pipeline writes `output/merged_data.parquet` with one row per loan,
including aggregated payment metrics and a delinquency flag.

## Log file

The pipeline logged messages and stats into 'log/logger_<current_date>.txt

## Tests

```bash
pytest tests/
```

## Future Works
To make the Loader parents library and LoanLoader and PaymentLoader to be the child class of Loader.
Implement Factory Design pattern on Loanloader and Payment Loader.
