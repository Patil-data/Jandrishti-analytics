
import pandas as pd
from pathlib import Path

datasets = {
    "ASSEMBLY ELECTIONS": "data/All_States_AE.csv.gz",
    "GENERAL ELECTIONS": "data/All_States_GE.csv.gz"
}

for name, path in datasets.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    df = pd.read_csv(path, compression="gzip", low_memory=False)

    print("\nDATASET SHAPE:")
    print(df.shape)

    print("\nCOLUMN NAMES:")
    for col in df.columns:
        print(col)

    print("\nMISSING VALUES:")
    missing = df.isnull().sum()
    print(missing[missing > 0].to_string())

    print("\nDUPLICATE ROWS:")
    print(df.duplicated().sum())

    print("\nFIRST 3 RECORDS:")
    print(df.head(3).to_string(index=False))

print("\nINSPECTION COMPLETE!")
