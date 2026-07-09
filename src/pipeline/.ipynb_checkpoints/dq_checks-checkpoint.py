import pandas as pd
from datetime import datetime, timedelta


class DataQualityCheck:
    """
    Performs row-level data quality checks on a pandas DataFrame across:
        1. Freshness             - are one or more date columns within an acceptable age?
        2. Completeness          - are one or more columns/groups populated (not null)?
        3. Uniqueness            - are one or more key combinations free of duplicates?
        4. Referential Integrity - do one or more FK columns exist in their reference sets?

    After running checks, the DataFrame can be split into:
        - good_df: rows that passed all checks
        - bad_df:  rows that failed at least one check, with a
                   'dq_failure_reasons' column explaining why
    """

    def __init__(self, df: pd.DataFrame, name: str = "dataframe"):
        self.df = df.copy()
        self.name = name
        self.summary = []
        self._row_failures = {idx: [] for idx in self.df.index}

    # ---------- Internal helpers ----------
    def _flag_rows(self, mask: pd.Series, reason: str):
        for idx in self.df.index[mask]:
            self._row_failures[idx].append(reason)

    def _record_summary(self, check_type, passed, details):
        self.summary.append({
            "check_type": check_type,
            "dataframe": self.name,
            "passed": passed,
            "details": details,
            "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    @staticmethod
    def _normalize_to_list(value):
        """Allow a single value or a list to be passed interchangeably."""
        if value is None:
            return []
        if isinstance(value, (list, tuple, set)):
            return list(value)
        return [value]

    # ---------- 1. Freshness ----------
    def check_freshness(self, date_columns, current_time, max_age_hours=24):
        """
        date_columns: str or list[str]
        current_time: datetime object to compare the max date against
        max_age_hours: single number applied to all, or dict {column: max_age_hours}
        """
        columns = self._normalize_to_list(date_columns)
    
        for col in columns:
            if col not in self.df.columns:
                self._record_summary("freshness", False, {"error": f"Column '{col}' not found"})
                continue
    
            # Determine the max age for this specific column
            if isinstance(max_age_hours, dict):
                col_max_age = max_age_hours.get(col)
                if col_max_age is None:
                    self._record_summary(
                        "freshness", False,
                        {"error": f"No max_age_hours specified for column '{col}'"}
                    )
                    continue
            else:
                col_max_age = max_age_hours
    
            # Parse column to datetime
            parsed = pd.to_datetime(self.df[col], errors="coerce")
            
            # Get the maximum (most recent) date in the column
            max_date = parsed.max()
    
            # If the column is completely empty or all rows are NaT
            if pd.isnull(max_date):
                self._record_summary(
                    "freshness", False, 
                    {"column": col, "error": "Column contains no valid dates"}
                )
                continue
    
            # Calculate age of the most recent data point compared to the passed datetime
            age = current_time - max_date
            is_stale = age > timedelta(hours=col_max_age)
    
            # Flag the entire column/table status (since it's a table-level metric now, 
            # flag_rows might not apply row-by-row, but we pass an all-True mask if stale)
            if is_stale:
                self._flag_rows(pd.Series(True, index=self.df.index), f"stale_table:{col}>{col_max_age}h")
    
            self._record_summary(
                "freshness", not is_stale,
                {
                    "column": col, 
                    "max_age_hours": col_max_age, 
                    "max_date_found": str(max_date),
                    "age_hours": age.total_seconds() / 3600
                }
            )
            
        return self

    # ---------- 2. Completeness ----------
    def check_completeness(self, checks):
        """
        Flags rows with nulls in one or more column groups.

        checks: can be provided in several forms:
            - a single column name:      "name"
            - a list of column names:    ["id", "name"]           -> each checked independently
            - a single dict:              {"columns": ["id","name"], "threshold": 1.0}
            - a list of dicts:            [
                                             {"columns": ["id"], "threshold": 1.0},
                                             {"columns": ["email"], "threshold": 0.95}
                                           ]

        'threshold' is the minimum required non-null rate (default 1.0 = no nulls allowed).
        Note: threshold affects only the aggregate pass/fail in the summary;
        individual null rows are still flagged in bad_df regardless of threshold.
        """
        # Normalize into a list of check dicts
        if isinstance(checks, dict):
            checks = [checks]
        elif isinstance(checks, str):
            checks = [{"columns": [checks]}]
        elif isinstance(checks, (list, tuple, set)):
            # could be a list of column names OR a list of dicts
            if all(isinstance(c, dict) for c in checks):
                checks = list(checks)
            else:
                # treat as list of column names, each checked independently
                checks = [{"columns": [c]} for c in checks]

        for check in checks:
            columns = self._normalize_to_list(check.get("columns"))
            threshold = check.get("threshold", 1.0)

            missing_cols = [c for c in columns if c not in self.df.columns]
            if missing_cols:
                self._record_summary("completeness", False, {"error": f"Column(s) not found: {missing_cols}"})
                continue

            total_rows = len(self.df)
            null_mask = self.df[columns].isnull().any(axis=1)
            non_null_count = total_rows - int(null_mask.sum())
            completeness_rate = non_null_count / total_rows if total_rows > 0 else 1.0
            group_passed = completeness_rate >= threshold

            # flag each individually null column so reasons are specific
            for col in columns:
                col_null_mask = self.df[col].isnull()
                self._flag_rows(col_null_mask, f"null:{col}")

            self._record_summary(
                "completeness", group_passed,
                {
                    "columns": columns,
                    "threshold": threshold,
                    "completeness_rate": round(completeness_rate, 4),
                    "incomplete_row_count": int(null_mask.sum())
                }
            )
        return self

    # ---------- 3. Uniqueness ----------
    def check_uniqueness(self, checks):
        """
        Flags rows that are duplicates for one or more key combinations.

        checks: can be provided in several forms:
            - a single column name:        "id"
            - a single composite key:      ["id", "region"]
            - multiple independent checks: [["id"], ["email"]]
            - a single dict:                {"columns": ["id"]}
            - a list of dicts:               [
                                                {"columns": ["id"]},
                                                {"columns": ["email"]},
                                                {"columns": ["id", "region"]}
                                              ]
        """
        # Normalize into a list of check dicts, each representing one key group
        if isinstance(checks, dict):
            checks = [checks]
        elif isinstance(checks, str):
            checks = [{"columns": [checks]}]
        elif isinstance(checks, (list, tuple, set)):
            if all(isinstance(c, dict) for c in checks):
                checks = list(checks)
            elif all(isinstance(c, (list, tuple, set)) for c in checks):
                # list of composite keys, e.g. [["id"], ["email"], ["id","region"]]
                checks = [{"columns": list(c)} for c in checks]
            else:
                # flat list of column names treated as a single composite key
                checks = [{"columns": list(checks)}]

        for check in checks:
            columns = self._normalize_to_list(check.get("columns"))

            missing_cols = [c for c in columns if c not in self.df.columns]
            if missing_cols:
                self._record_summary("uniqueness", False, {"error": f"Column(s) not found: {missing_cols}"})
                continue

            duplicate_mask = self.df.duplicated(subset=columns, keep=False)
            key_label = "+".join(columns)
            self._flag_rows(duplicate_mask, f"duplicate:{key_label}")

            self._record_summary(
                "uniqueness", int(duplicate_mask.sum()) == 0,
                {"key_columns": columns, "duplicate_row_count": int(duplicate_mask.sum())}
            )
        return self

    # ---------- 4. Referential Integrity ----------
    def check_referential_integrity(self, checks):
        """
        checks: a single dict, or a list of dicts, e.g.
            [
                {"column": "customer_id", "reference_values": valid_customer_ids, "reference_name": "customers"},
                {"column": "product_id",  "reference_values": valid_product_ids,  "reference_name": "products"}
            ]
        """
        if isinstance(checks, dict):
            checks = [checks]

        for check in checks:
            column = check.get("column")
            reference_values = check.get("reference_values")
            reference_name = check.get("reference_name", "reference")

            if column is None or column not in self.df.columns:
                self._record_summary("referential_integrity", False, {"error": f"Column '{column}' not found"})
                continue

            ref_set = set(reference_values) if reference_values is not None else set()
            not_null_mask = self.df[column].notnull()
            invalid_mask = not_null_mask & ~self.df[column].isin(ref_set)

            self._flag_rows(invalid_mask, f"invalid_ref:{column}->{reference_name}")

            self._record_summary(
                "referential_integrity", int(invalid_mask.sum()) == 0,
                {"column": column, "reference": reference_name, "invalid_row_count": int(invalid_mask.sum())}
            )
        return self

    # ---------- Run everything together ----------
    def run_all(self, config: dict):
        if "freshness" in config:
            self.check_freshness(**config["freshness"])
        if "completeness" in config:
            self.check_completeness(config["completeness"])
        if "uniqueness" in config:
            self.check_uniqueness(config["uniqueness"])
        if "referential_integrity" in config:
            self.check_referential_integrity(config["referential_integrity"])
        return self

    # ---------- Split into good/bad DataFrames ----------
    def split(self):
        failure_series = pd.Series(
            {idx: "|".join(reasons) if reasons else "" for idx, reasons in self._row_failures.items()}
        )
        bad_mask = failure_series != ""

        good_df = self.df.loc[~bad_mask].copy()
        bad_df = self.df.loc[bad_mask].copy()
        bad_df["dq_failure_reasons"] = failure_series.loc[bad_mask]

        return good_df, bad_df

    # ---------- Summary ----------
    def get_summary(self):
        overall_passed = all(r["passed"] for r in self.summary) if self.summary else True
        total_bad = sum(1 for reasons in self._row_failures.values() if reasons)
        return {
            "dataframe": self.name,
            "overall_passed": overall_passed,
            "total_rows": len(self.df),
            "bad_row_count": total_bad,
            "good_row_count": len(self.df) - total_bad,
            "checks": self.summary
        }

    def get_summary_df(self):
        return pd.DataFrame(self.summary)