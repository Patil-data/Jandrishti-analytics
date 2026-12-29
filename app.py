"""Jan Drishti Analytics - run with: streamlit run app.py"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent

# Old or differently spelt names -> the name used on the map
RENAME = {
    "Mysore": "Karnataka",
    "Madras": "Tamil Nadu",
    "Goa,_Daman_&_Diu": "Goa",
    "Goa_Daman_&_Diu": "Goa",
    "Dadra_&_Nagar_Haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "Daman_&_Diu": "Dadra and Nagar Haveli and Daman and Diu",
    "Dadra & Nagar Haveli And Daman & Diu": "Dadra and Nagar Haveli and Daman and Diu",
    "Andaman_&_Nicobar_Islands": "Andaman and Nicobar Islands",
    "Jammu_&_Kashmir": "Jammu and Kashmir",
}


def summarise_election(group):
    """Numbers for one state in one election."""
    winners = group[group["Position"] == 1]
    seats = group.drop_duplicates(["State_Name", "Constituency_No", "Constituency_Name"])
    candidates = group[~group["is_nota"]]

    total_votes = group["Votes"].sum()
    seats_won = winners["Party"].value_counts()
    votes = candidates.groupby("Party")["Votes"].sum().sort_values(ascending=False)
    # every party that won a seat, plus the top 5 by votes
    parties = list(dict.fromkeys(list(seats_won.index) + list(votes.index[:5])))

    turnout = winners["Turnout_Percentage"].dropna()
    month = winners["month"].dropna()
    closest = winners[winners["Margin"] > 0].nsmallest(5, "Margin")

    return {
        "m": int(month.mode().iloc[0]) if len(month) else 0,
        "seats": len(winners),
        "electors": int(seats["Electors"].fillna(0).sum()),
        "turnout": round(float(turnout.mean()), 1) if len(turnout) else None,
        "cands": len(candidates),
        "womenC": int(candidates["is_woman"].sum()),
        "womenW": int(winners["is_woman"].sum()),
        "men": int(candidates["Sex"].astype(str).str.upper().isin(["M", "MALE"]).sum()),
        "parties": [
            [p, int(seats_won.get(p, 0)),
             round(float(votes.get(p, 0)) / total_votes * 100, 1) if total_votes else 0]
            for p in parties
        ],
        "close": [
            [r.Constituency_Name, r.Candidate, r.Party, int(r.Margin)]
            for r in closest.itertuples()
        ],
    }


def load_results():
    results = {}
    for kind, file in [("AE", "All_States_AE"), ("GE", "All_States_GE")]:
        df = pd.read_csv(ROOT / "data" / f"{file}.csv.gz", low_memory=False)
        df = df[df["Poll_No"] == 0].copy()  # main elections only, no by-elections
        df["state"] = df["State_Name"].map(lambda s: RENAME.get(s, s.replace("_", " ")))
        df["is_woman"] = df["Sex"].astype(str).str.upper().isin(["F", "FEMALE"])
        df["is_nota"] = (df["Party"] == "NOTA") | df["Candidate"].astype(str).str.upper().isin(
            ["NOTA", "NONE OF THE ABOVE"]
        )
        df["Party"] = df["Party"].fillna("Unknown")

        for (state, number, year), group in df.groupby(["state", "Assembly_No", "Year"]):
            if not (group["Position"] == 1).any():
                continue
            row = {"y": int(year), "no": int(number), **summarise_election(group)}
            results.setdefault(state, {}).setdefault(kind, []).append(row)

    for state in results.values():
        for rows in state.values():
            rows.sort(key=lambda r: (r["y"], r["m"]))
    return results


@st.cache_data(show_spinner="Reading election data...")
def build_page():
    def as_script(value):
        return value.replace("</", "<\\/")

    html = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
    map_json = (ROOT / "dashboard" / "map.json").read_text(encoding="utf-8")
    data_json = json.dumps(load_results(), separators=(",", ":"), ensure_ascii=False)
    return html.replace("__DATA__", as_script(data_json)).replace("__MAP__", as_script(map_json))


st.set_page_config(page_title="Jan Drishti Analytics", layout="wide")

# Let the dashboard fill the whole browser window, so state pop-ups open in view
st.markdown(
    """<style>
    header[data-testid="stHeader"], footer {display: none}
    .block-container {padding: 0 !important; max-width: 100% !important}
    iframe {height: 100vh !important; display: block}
    </style>""",
    unsafe_allow_html=True,
)

st.iframe(build_page(), height=900)
