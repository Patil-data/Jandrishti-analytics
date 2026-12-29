
import pandas as pd
from pathlib import Path

# Project directories
DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")

OUTPUT_DIR.mkdir(exist_ok=True)


def load_election_data(file_path):
    """Load and standardize an election dataset."""

    df = pd.read_csv(
        file_path,
        compression="gzip",
        low_memory=False
    )

    # Remove accidental whitespace from column names
    df.columns = df.columns.str.strip()

    # Standardize text fields
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for col in text_columns:
        df[col] = df[col].apply(
            lambda x: x.strip() if isinstance(x, str) else x
        )

    # Convert numerical fields
    numeric_columns = [
        "Year",
        "Votes",
        "Valid_Votes",
        "Electors",
        "Position",
        "Vote_Share_Percentage",
        "Turnout_Percentage",
        "Margin",
        "Margin_Percentage",
        "Age",
        "N_Cand"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

    return df


def generate_quality_report(df, dataset_name):
    """Generate a data-quality summary."""

    report = {
        "Dataset": dataset_name,
        "Total_Rows": len(df),
        "Total_Columns": len(df.columns),
        "Duplicate_Rows": int(df.duplicated().sum()),
        "Missing_Cells": int(df.isnull().sum().sum()),
        "Missing_Percentage": round(
            df.isnull().sum().sum()
            / (len(df) * len(df.columns)) * 100, 2
        )
    }

    return report


def process_datasets():

    datasets = {
        "Assembly Elections": "All_States_AE.csv.gz",
        "General Elections": "All_States_GE.csv.gz"
    }

    reports = []

    for name, filename in datasets.items():

        print(f"\nProcessing {name}...")

        file_path = DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        df = load_election_data(file_path)

        # Preserve original rows and add a data-quality flag
        df["Data_Quality_Check"] = (
            df["Year"].notna()
            & df["State_Name"].notna()
            & df["Constituency_Name"].notna()
            & df["Candidate"].notna()
        )

        # Generate report
        report = generate_quality_report(df, name)
        reports.append(report)

        # Save cleaned dataset
        output_name = (
            "assembly_clean.csv.gz"
            if "Assembly" in name
            else "general_clean.csv.gz"
        )

        df.to_csv(
            OUTPUT_DIR / output_name,
            index=False,
            compression="gzip"
        )

        print(f"Rows processed: {len(df):,}")
        print(f"Columns: {len(df.columns)}")
        print(f"Saved: outputs/{output_name}")

    # Save quality report
    report_df = pd.DataFrame(reports)

    report_df.to_csv(
        OUTPUT_DIR / "data_quality_report.csv",
        index=False
    )

    print("\nDATA CLEANING COMPLETED!")
    print(report_df.to_string(index=False))


if __name__ == "__main__":
    process_datasets()
