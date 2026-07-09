"""
Helix Lending Data Pipeline

This is the main entry point for the Helix Lending data processing pipeline.
It loads loan and payment data from the source files, transforms and merges
them, applies a delinquency calculation, and writes the final output to disk.

Usage:
    python main.py
"""

import os
import time
from datetime import datetime, timezone
from typing import List, Dict, Any

import pandas as pd

from pipeline.loaders import LoanLoader, PaymentLoader
from pipeline.transformers import DataTransformer
from pipeline.writer import OutputWriter
from pipeline.dq_checks import DataQualityCheck
from pipeline.loggers import ProcessLogger


DATA_DIR = "../data"
OUTPUT_DIR = "./output"


def main():
    """
    Main entry point for the pipeline.

    This function orchestrates the data pipeline by calling the appropriate
    components in sequence: loading the source data, transforming and merging
    it, and writing the resulting dataset to the output directory.

    Returns:
        None
    """
    # Define Logger
    now_str = datetime.now().strftime("%Y_%m_%d")
    logger = ProcessLogger(os.path.join("./log", f"logger_{now_str}.txt"))
    
    print("Starting Helix Lending data pipeline...")
    start_time = time.time()

    # Load loans
    loan_loader = LoanLoader(os.path.join(DATA_DIR, "loans.csv"))
    loans = loan_loader.load()
    print(f"Loaded {len(loans)} loans")

    dq = DataQualityCheck(loans, name="loans")

    dq.run_all({
        "freshness": {
            "date_columns": "origination_date",
            "current_time" : datetime.strptime("2023-12-22 13:30:00", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc),
            "max_age_hours": 24  # per-column limits
        },
        "completeness": [
            {"columns": ["loan_id"], "threshold": 1.0},
            {"columns": ["customer_id"], "threshold": 1.0},
            {"columns": ["principal_amount"], "threshold": 0.7}   # allow up to 10% nulls
        ],
        "uniqueness": [
            {"columns": ["loan_id"]},                
            {"columns": ["customer_id"]},             

        ],
        "referential_integrity": {
            "checks": [
                {"column": "origination_channel", "reference_values": ['partner', 'branch', 'online', 'broker'], "reference_name": "origination_channel"},
                {"column": "product_type", "reference_values": ['PERSONAL', 'STUDENT', 'AUTO', 'MORTGAGE'], "reference_name": "product_type"}
            ]
        },
    })
    
    good_df, bad_df = dq.split()
    #print(bad_df
    stat = "ERROR" if len(bad_df) > 0 else "SUCCESS",

    logger.log(
        row_count=len(good_df),
        source="loans DQ Checks",
        destination="",
        error_count=len(bad_df),
        status= stat,
        remarks=dq.get_summary()
    )
    print(dq.get_summary())

    # Load payments
    payment_loader = PaymentLoader(os.path.join(DATA_DIR, "payments.jsonl"))
    payments = payment_loader.load()
    print(f"Loaded {len(payments)} payments")

    dq = DataQualityCheck(payments, name="payments")

    dq.run_all({
        "freshness": {
            "date_columns": "timestamp",
            "current_time" : datetime.strptime("2023-12-22 13:30:00", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc),
            "max_age_hours": 24  # per-column limits
        },
        "completeness": [
            {"columns": ["amount","loan_id"], "threshold": 1.0},
            {"columns": ["timestamp"], "threshold": 1.0},
            {"columns": ["principal_amount"], "threshold": 0.5}   # allow up to 10% nulls
        ],
        "uniqueness": [
            {"columns": ["payment_id","loan_id"]},                
        ],
    })
    
    good_df, bad_df = dq.split()
    #print(bad_df
    stat = "ERROR" if len(bad_df) > 0 else "SUCCESS",

    logger.log(
        row_count=len(good_df),
        source="payments DQ Checks",
        destination="",
        error_count=len(bad_df),
        status= stat,
        remarks=dq.get_summary()
    )
    print(dq.get_summary())

    # Transform and merge
    transformer = DataTransformer()
    merged = transformer.merge_loans_and_payments(loans, payments)
    print(f"Merged into {len(merged)} records")

    # Calculate delinquency
    merged = transformer.calculate_delinquency(merged)

    # Write output
    writer = OutputWriter(OUTPUT_DIR)
    writer.write(merged)

    elapsed = time.time() - start_time
    print(f"Pipeline complete in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
