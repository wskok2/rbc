"""
Data transformers for the Helix Lending pipeline.

This module handles the merging of loan and payment data and the calculation
of derived business metrics such as delinquency status.
"""

from typing import Dict, Any

import pandas as pd


class DataTransformer:
    """Transforms and merges loan and payment data."""

    def merge_loans_and_payments(
        self, loans: pd.DataFrame, payments: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Merge loans and payments into a single denormalized DataFrame.

        Payments are aggregated by loan_id to produce a total paid amount and
        a payment count for each loan. The result is then left-joined onto
        the loans DataFrame so that every loan is represented in the output.

        Args:
            loans: DataFrame of loan records.
            payments: DataFrame of payment records.

        Returns:
            Merged DataFrame with one row per loan, including aggregated
            payment metrics.
        """
        # Aggregate payments by loan
        payment_summary = (
            payments.groupby("loan_id")
            .agg(total_paid=("amount", "sum"), payment_count=("payment_id", "count"))
            .reset_index()
        )

        # Merge with loans
        merged = loans.merge(payment_summary, on="loan_id", how="left")

        # Fill NaN for loans with no payments
        merged["total_paid"] = merged["total_paid"].fillna(0)
        merged["payment_count"] = merged["payment_count"].fillna(0).astype(int)

        return merged

    def calculate_delinquency(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate delinquency status for each loan.

        A loan is considered delinquent if the total paid is less than 50%
        of the principal amount. This is a simplified heuristic.

        Args:
            df: Merged loan-and-payment DataFrame.

        Returns:
            DataFrame with two new columns: `expected_paid` and `is_delinquent`.
        """
        df = df.copy()
        df["expected_paid"] = df["principal_amount"] * 0.5
        df["is_delinquent"] = df["total_paid"] < df["expected_paid"]
        return df

    def summarize_by_product(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Produce a summary of loans grouped by product type.

        Args:
            df: Merged DataFrame.

        Returns:
            DataFrame with one row per product type.
        """
        summary = (
            df.groupby("product_type")
            .agg(
                loan_count=("loan_id", "count"),
                total_principal=("principal_amount", "sum"),
                delinquency_rate=("is_delinquent", "mean"),
            )
            .reset_index()
        )
        return summary
