
import pandas as pd
from pathlib import Path

OUTPUT_DIR = Path("outputs")


def load_clean_data(election_type="general"):
    filename = (
        "general_clean.csv.gz"
        if election_type == "general"
        else "assembly_clean.csv.gz"
    )

    return pd.read_csv(
        OUTPUT_DIR / filename,
        compression="gzip",
        low_memory=False
    )


def get_winners(df):
    winners = df[df["Position"] == 1].copy()

    return winners[
        [
            "Year", "State_Name", "Constituency_Name",
            "Candidate", "Party", "Votes",
            "Vote_Share_Percentage", "Margin",
            "Turnout_Percentage"
        ]
    ].sort_values(["Year", "State_Name"])


def get_state_turnout(df):
    # One winner row per constituency prevents repeated
    # constituency-level turnout from being counted multiple times.
    winners = get_winners(df)

    return (
        winners.groupby(["Year", "State_Name"], as_index=False)
        ["Turnout_Percentage"]
        .mean()
        .rename(columns={
            "Turnout_Percentage": "Average_Turnout"
        })
        .sort_values(["Year", "Average_Turnout"],
                     ascending=[True, False])
    )


def get_party_performance(df):
    valid = df.dropna(subset=["Party", "Votes"]).copy()

    return (
        valid.groupby(["Year", "Party"], as_index=False)
        .agg(
            Total_Votes=("Votes", "sum"),
            Constituencies_Contested=("Constituency_Name", "nunique")
        )
        .sort_values(["Year", "Total_Votes"],
                     ascending=[True, False])
    )


def get_closest_contests(df, limit=20):
    winners = get_winners(df)

    valid = winners[
        winners["Margin"].notna()
        & (winners["Margin"] > 0)
        & (winners["Votes"] > 0)
    ]

    return (
        valid.sort_values("Margin", ascending=True)
        .head(limit)
    )


def get_top_candidates(df, limit=20):
    return (
        df.dropna(subset=["Candidate", "Votes"])
        .sort_values("Votes", ascending=False)
        [
            [
                "Year", "State_Name", "Constituency_Name",
                "Candidate", "Party", "Votes",
                "Vote_Share_Percentage"
            ]
        ]
        .head(limit)
    )


if __name__ == "__main__":
    print("Loading General Election data...")
    df = load_clean_data("general")

    print("\n1. Election Winners")
    print(get_winners(df).head(5).to_string(index=False))

    print("\n2. State-wise Average Turnout")
    print(get_state_turnout(df).head(5).to_string(index=False))

    print("\n3. Party Performance")
    print(get_party_performance(df).head(5).to_string(index=False))

    print("\n4. Closest Contests")
    print(get_closest_contests(df).head(5).to_string(index=False))

    print("\n5. Top Candidates")
    print(get_top_candidates(df).head(5).to_string(index=False))

    print("\nANALYSIS ENGINE TEST COMPLETED!")
