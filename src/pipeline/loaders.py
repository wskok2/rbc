"""
Data loaders for the Helix Lending pipeline.

This module provides loader classes for reading loan and payment data from
the source files into pandas DataFrames.
"""

import json, os
from datetime import datetime
from typing import List, Dict, Any, Optional
from .loggers import ProcessLogger

import pandas as pd


class LoanLoader:
    """Loads loan data from a CSV file."""
    
    
    def __init__(self, filepath: str):
        """
        Initialize the LoanLoader.

        Args:
            filepath: Path to the loans CSV file.
        """
        self.filepath = filepath
        now_str = datetime.now().strftime("%Y_%m_%d")
        self.logger = ProcessLogger(os.path.join("./log", f"logger_{now_str}.txt"))

    def load(self) -> pd.DataFrame:
        """
        Load loans from the CSV file and apply basic type conversions.

        Returns:
            A pandas DataFrame containing the loan data, with numeric and
            date columns converted to their appropriate types.
        """
        try:
            df = pd.read_csv(self.filepath)
        except Exception as e:
            print(f"Error loading loans: {e}")
            #return pd.DataFrame()

        self.logger.log(
            row_count=len(df),
            source=self.filepath,
            destination="memory",
            error_count=0,
            status="SUCCESS",
            remarks=f"Loading {self.filepath} to memory."
        )

        # Convert numeric columns
        df["principal_amount"] = pd.to_numeric(df["principal_amount"], errors="coerce")
        df["interest_rate"] = pd.to_numeric(df["interest_rate"], errors="coerce")
        df["term_months"] = pd.to_numeric(df["term_months"], errors="coerce")

        # Convert date column
        df["origination_date"] = pd.to_datetime(df["origination_date"],utc=True, errors="coerce")

        # Upper Case all columns
        df["product_type"] = df["product_type"].str.upper()

        return df


class PaymentLoader:
    """Loads payment data from a JSONL file."""

    def __init__(self, filepath: str):
        """
        Initialize the PaymentLoader.

        Args:
            filepath: Path to the payments JSONL file.
        """
        self.filepath = filepath
        now_str = datetime.now().strftime("%Y_%m_%d")
        self.logger = ProcessLogger(os.path.join("./log", f"logger_{now_str}.txt"))

    def load(self) -> pd.DataFrame:
        """
        Load payments from the JSONL file.

        Each line of the file is parsed as a JSON object and added to a list
        of records, which is then converted into a pandas DataFrame. Lines
        that fail to parse are skipped.

        Returns:
            A pandas DataFrame containing the payment data.
        """
        records = []
        with open(self.filepath, "r") as f:
            for line in f:
                try:
                    records.append(json.loads(line))
                except Exception:
                    pass

        df = pd.DataFrame(records)

        self.logger.log(
            row_count=len(df),
            source=self.filepath,
            destination="memory",
            error_count=0,
            status="SUCCESS",
            remarks=f"Loading {self.filepath} to memory."
        )
        
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

        return df
