"""
Output writer for the Helix Lending pipeline.

This module writes the final transformed DataFrame to a Parquet file in the
configured output directory.
"""

import os
from typing import Optional

import pandas as pd


class OutputWriter:
    """Writes transformed DataFrames to the output directory."""

    def __init__(self, output_dir: str):
        """
        Initialize the OutputWriter.

        Args:
            output_dir: Directory where output files will be written. Created
                if it does not already exist.
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def write(self, df: pd.DataFrame) -> None:
        """
        Write the DataFrame to a Parquet file.

        Args:
            df: DataFrame to write.

        Returns:
            None
        """
        output_path = os.path.join(self.output_dir, "merged_data.parquet")
        df.to_parquet(output_path)
        print(f"Wrote {len(df)} records to {output_path}")
