
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import re
from streamlit_plotly_events import plotly_events

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="JanDrishti Analytics | India's Election Intelligence",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------------------------------------------------
# DESIGN SYSTEM
# ---------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background:
        radial-gradient(circle at 8% 10%, rgba(124,58,237,.16), transparent 28%),
        radial-gradient(circle at 90% 22%, rgba(16,185,129,.13), transparent 26%),
        linear-gradient(135deg, #080d1c 0%, #10152a 48%, #0b1220 100%);
    color: #f8fafc;
}
.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}
header, footer {visibility: hidden;}
[data-testid="stSidebar"] {display:none;}
h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #ffffff;
}
p, label, span { color: #dbe4f0; }

.hero {
    min-height: 360px;
    border-radius: 28px;
    padding: 52px 55px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background:
      linear-gradient(90deg, rgba(5,10,25,.96) 0%, rgba(5,10,25,.78) 48%, rgba(5,10,25,.28) 100%),
      linear-gradient(0deg, rgba(7,12,25,.25), rgba(7,12,25,.10)),
      url("https://commons.wikimedia.org/wiki/Special:FilePath/Parliament_of_India_in_New_Delhi_02.jpg");
    background-size: cover;
    background-position: center 43%;
    border: 1px solid rgba(255,255,255,.15);
    box-shadow: 0 24px 70px rgba(0,0,0,.35);
    margin-bottom: 25px;
}
.hero-kicker {
    color: #a7f3d0;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(36px, 5vw, 62px);
    line-height: 1.04;
    font-weight: 800;
    color: white;
    max-width: 760px;
    margin: 14px 0;
}
.hero-sub {
    font-size: 17px;
    color: #dbeafe;
    max-width: 650px;
    line-height: 1.6;
}
.hero-tag {
    display: inline-block;
    width: fit-content;
    margin-top: 20px;
    padding: 9px 16px;
    border-radius: 30px;
    color: #ecfdf5;
    background: rgba(16,185,129,.18);
    border: 1px solid rgba(110,231,183,.45);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}
.section-eyebrow {
    color: #a78bfa;
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: 800;
    text-transform: uppercase;
}
.section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 700;
    color: #fff;
    margin: 3px 0 14px 0;
}
.kpi {
    border-radius: 22px;
    padding: 21px 23px;
    min-height: 132px;
    border: 1px solid rgba(255,255,255,.16);
    box-shadow: 0 14px 35px rgba(0,0,0,.20);
    position: relative;
    overflow: hidden;
}
.kpi:after {
    content: "";
    position: absolute;
    width: 120px; height: 120px;
    border-radius: 50%;
    right: -35px; top: -45px;
    background: rgba(255,255,255,.12);
}
.kpi-label {
    color: rgba(255,255,255,.82);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
}
.kpi-value {
    color: white;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 34px;
    font-weight: 800;
    margin-top: 12px;
}
.kpi-note { color: rgba(255,255,255,.82); font-size: 11px; margin-top: 3px; }
.kpi-purple {background:linear-gradient(135deg,#6d28d9,#9333ea);}
.kpi-green {background:linear-gradient(135deg,#047857,#10b981);}
.kpi-blue {background:linear-gradient(135deg,#1d4ed8,#06b6d4);}
.kpi-pink {background:linear-gradient(135deg,#be185d,#e879a8);}
.kpi-orange {background:linear-gradient(135deg,#c2410c,#f59e0b);}
.kpi-teal {background:linear-gradient(135deg,#0f766e,#2dd4bf);}

.panel {
    background: linear-gradient(145deg, rgba(30,41,68,.88), rgba(15,23,42,.88));
    border: 1px solid rgba(148,163,184,.20);
    border-radius: 23px;
    padding: 20px 22px;
    box-shadow: 0 16px 40px rgba(0,0,0,.18);
}
div[data-testid="stSelectbox"] label,
div[data-testid="stRadio"] label {
    color: #c4b5fd !important;
    font-weight: 700;
}
.stButton button {
    border-radius: 12px;
    border: 1px solid rgba(167,139,250,.45);
    background: linear-gradient(90deg,#6d28d9,#0f766e);
    color: white;
    font-weight: 700;
}
div[data-testid="stDataFrame"] {
    border: 1px solid rgba(148,163,184,.2);
    border-radius: 15px;
}
hr {border-color: rgba(148,163,184,.2);}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# DATA LOADING
# ---------------------------------------------------------
@st.cache_data
def load_data(file_path):
    return pd.read_csv(file_path, compression="gzip", low_memory=False)

@st.cache_data
def load_geojson():
    url = "https://raw.githubusercontent.com/civictech-India/INDIA-GEO-JSON-Datasets/main/india_states2.json"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()

def clean_name(value):
    value = str(value).lower().strip()
    value = value.replace("&", "and")
    value = re.sub(r"[_\-]+", " ", value)
    value = re.sub(r"[^a-z0-9 ]", "", value)
    return re.sub(r"\s+", " ", value).strip()

def find_state_property(geojson, dataset_states):
    features = geojson.get("features", [])
    if not features:
        raise ValueError("The India map file contains no state features.")

    best_key = None
    best_score = -1
    dataset_names = {clean_name(x) for x in dataset_states}

    for key in features[0].get("properties", {}).keys():
        geo_names = {
            clean_name(feature.get("properties", {}).get(key, ""))
            for feature in features
        }
        score = len(dataset_names.intersection(geo_names))
        if score > best_score:
            best_score = score
            best_key = key

    if best_key is None or best_score == 0:
        raise ValueError("Could not match state names in the map file.")

    return best_key

@st.cache_data
def prepare_map_data(geojson, states):
    property_key = find_state_property(geojson, states)
    return geojson, property_key

# ---------------------------------------------------------
# SMALL HELPERS
# ---------------------------------------------------------
def metric_card(label, value, note, colour):
    st.markdown(f"""
    <div class="kpi {colour}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)

def format_number(number):
    return f"{number:,.0f}"

def winners_for_year(data):
    winners = data[data["Position"] == 1].copy()
    if "Votes" in winners.columns:
        winners = winners[winners["Votes"].fillna(0) > 0]
    return winners

# ---------------------------------------------------------
# STATE POPUP
# ---------------------------------------------------------
@st.dialog("STATE ELECTION INTELLIGENCE", width="large")
state_history = df[
    df["State_Name"].apply(clean_name) == clean_name(matched_state)
].copy()

show_state_popup(matched_state, winners_for_year(state_history), state_history):
    state_winners = winners[
        winners["State_Name"].apply(clean_name) == clean_name(state_name)
    ].copy()

    state_candidates = all_candidates[
        all_candidates["State_Name"].apply(clean_name) == clean_name(state_name)
    ].copy()

    if state_winners.empty:
        st.info("No winner records are available for this state in the selected year.")
        return

    total_votes = state_candidates["Votes"].fillna(0).sum()
    avg_turnout = state_winners["Turnout_Percentage"].dropna().mean()
    leading_party = state_winners["Party"].mode()
    leading_party = leading_party.iloc[0] if not leading_party.empty else "Not available"

    a, b, c = st.columns(3)
    a.metric("Constituencies", f"{len(state_winners):,}")
    b.metric("Total candidate votes", format_number(total_votes))
    c.metric("Average turnout", f"{avg_turnout:.1f}%" if pd.notna(avg_turnout) else "N/A")

    st.markdown(f"**Most frequent winning party:** `{leading_party}`")

    left, right = st.columns(2)

    with left:
        party_counts = state_winners["Party"].fillna("Unknown").value_counts().reset_index()
        party_counts.columns = ["Party", "Seats"]
        fig = px.pie(
            party_counts, names="Party", values="Seats", hole=.58,
            title="Constituencies won by party",
            color_discrete_sequence=["#a78bfa","#34d399","#22d3ee","#f472b6","#fbbf24","#818cf8"]
        )
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")

    with right:
        trend = state_winners.groupby("Year", as_index=False)["Turnout_Percentage"].mean()
        fig = px.line(
            trend, x="Year", y="Turnout_Percentage",
            title="Average turnout over time", markers=True
        )
        fig.update_traces(line_color="#34d399", line_width=3, marker_size=8)
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")

    st.markdown("#### Constituency winners")
    show_cols = [
        col for col in [
            "Year", "Constituency_Name", "Candidate", "Party",
            "Votes", "Vote_Share_Percentage", "Margin"
        ] if col in state_winners.columns
    ]
    st.dataframe(
        state_winners[show_cols].sort_values("Year", ascending=False),
        width="stretch",
        hide_index=True
    )

# ---------------------------------------------------------
# HERO
# ---------------------------------------------------------
st.markdown("""
<div class="hero">
    <div class="hero-kicker">India • Democracy • Data</div>
    <div class="hero-title">JAN<span style="color:#34d399">DRISHTI</span><br>ANALYTICS</div>
    <div class="hero-sub">
        Explore India's electoral landscape through decades of election data.
        Discover winning patterns, party performance, voter turnout and constituency-level insights.
    </div>
    <div class="hero-tag">HISTORICAL ELECTION INTELLIGENCE</div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# LOAD DATASET CHOICE
# ---------------------------------------------------------
st.markdown('<div class="section-eyebrow">Explore the numbers</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">India’s Electoral Pulse</div>', unsafe_allow_html=True)

election_type = st.radio(
    "Choose election dataset",
    ["Lok Sabha Elections", "State Assembly Elections"],
    horizontal=True,
    label_visibility="collapsed"
)

file_path = (
    "outputs/general_clean.csv.gz"
    if election_type == "Lok Sabha Elections"
    else "outputs/assembly_clean.csv.gz"
)

try:
    df = load_data(file_path)
except FileNotFoundError:
    st.error(f"Cannot find {file_path}. Please run the data-cleaning script first.")
    st.stop()

required = ["Year", "State_Name", "Constituency_Name", "Candidate", "Party", "Votes", "Position"]
missing = [col for col in required if col not in df.columns]
if missing:
    st.error(f"Required columns are missing: {missing}")
    st.stop()

df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
df["Votes"] = pd.to_numeric(df["Votes"], errors="coerce")
df["Position"] = pd.to_numeric(df["Position"], errors="coerce")

years = sorted(df["Year"].dropna().astype(int).unique().tolist())
if not years:
    st.error("No valid election years were found.")
    st.stop()

filter_col1, filter_col2, filter_col3 = st.columns([1.1, 1.1, 2])
with filter_col1:
    default_year = 2019 if election_type == "General Election" else 2023
    default_index = years.index(default_year) if default_year in years else len(years) - 1
    selected_year = st.selectbox("Election year", years, index=default_index)
with filter_col2:
    state_options = ["All India"] + sorted(df["State_Name"].dropna().unique().tolist())
    selected_state = st.selectbox("State focus", state_options)
with filter_col3:
    st.markdown(
        f"<div style='padding-top:32px;color:#a7f3d0;font-weight:700;'>"
        f"Viewing {election_type} • {selected_year}</div>",
        unsafe_allow_html=True
    )

year_df = df[df["Year"] == selected_year].copy()
if selected_state != "All India":
    year_df = year_df[
        year_df["State_Name"].apply(clean_name) == clean_name(selected_state)
    ]

winners = winners_for_year(year_df)
all_candidates = year_df.copy()

# ---------------------------------------------------------
# KPI METRICS — OFFSET / STAGGERED LAYOUT
# ---------------------------------------------------------
total_seats = len(winners)
total_votes = all_candidates["Votes"].fillna(0).sum()
turnout = winners["Turnout_Percentage"].dropna().mean() if "Turnout_Percentage" in winners else float("nan")
party_count = winners["Party"].nunique()

k1, k2, k3 = st.columns([1, 1.12, 1])
with k1:
    metric_card("Constituencies", format_number(total_seats), "Winner records in selected view", "kpi-purple")
with k2:
    metric_card("Total votes recorded", format_number(total_votes), "Sum of candidate votes", "kpi-green")
with k3:
    metric_card("Average turnout", f"{turnout:.1f}%" if pd.notna(turnout) else "N/A", "Average across winning constituency records", "kpi-blue")

st.write("")
k4, k5 = st.columns([1.12, 1])
with k4:
    metric_card("Winning parties", format_number(party_count), "Distinct parties with winning records", "kpi-pink")
with k5:
    metric_card("Election year", str(selected_year), election_type, "kpi-orange")

st.write("")
st.markdown("---")

# ---------------------------------------------------------
# INDIA MAP
# ---------------------------------------------------------
st.markdown('<div class="section-eyebrow">Explore India</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Click a state to unlock its story</div>', unsafe_allow_html=True)
st.caption("Each state is coloured by the party with the most constituency wins in the selected election year.")

try:
    geojson = load_geojson()
    geojson, property_key = prepare_map_data(
        geojson, df["State_Name"].dropna().unique().tolist()
    )

    map_winners = winners_for_year(df[df["Year"] == selected_year].copy())

map_data = map_winners.copy()
map_data["Map_State"] = map_data["State_Name"].apply(clean_name)
    map_data["Map_State"] = map_data["State_Name"].apply(clean_name)

    party_by_state = (
        map_data.groupby(["Map_State", "Party"])
        .size()
        .reset_index(name="Seats")
        .sort_values("Seats", ascending=False)
        .drop_duplicates("Map_State")
    )

    geo_names = {}
    for feature in geojson["features"]:
        geo_name = feature.get("properties", {}).get(property_key)
        if geo_name:
            geo_names[clean_name(geo_name)] = geo_name

    party_by_state["Geo_State"] = party_by_state["Map_State"].map(geo_names)
    party_by_state = party_by_state.dropna(subset=["Geo_State"])

    if party_by_state.empty:
        st.warning("The state names in the dataset did not match the map boundaries.")
    else:
        party_by_state["Party"] = party_by_state["Party"].fillna("Unknown")
        party_by_state["Hover"] = (
            party_by_state["Geo_State"] + "<br>Leading party: " +
            party_by_state["Party"] + "<br>Constituencies won: " +
            party_by_state["Seats"].astype(str)
        )

        palette = [
            "#8b5cf6", "#10b981", "#06b6d4", "#ec4899",
            "#f59e0b", "#3b82f6", "#14b8a6", "#f97316",
            "#a3e635", "#e879f9", "#f43f5e", "#818cf8"
        ]
        parties = party_by_state["Party"].unique().tolist()
        colour_map = {party: palette[i % len(palette)] for i, party in enumerate(parties)}

        fig_map = px.choropleth(
            party_by_state,
            geojson=geojson,
            locations="Geo_State",
            featureidkey=f"properties.{property_key}",
            color="Party",
            color_discrete_map=colour_map,
            hover_name="Geo_State",
            hover_data={"Party": True, "Seats": True, "Geo_State": False},
        )
        fig_map.update_geos(
            fitbounds="locations",
            visible=False,
            bgcolor="rgba(0,0,0,0)"
        )
        fig_map.update_traces(
            marker_line_color="rgba(255,255,255,.85)",
            marker_line_width=1.2,
            opacity=.94
        )
        fig_map.update_layout(
            height=690,
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#f8fafc"),
            legend_title_text="Leading party",
            legend=dict(orientation="h", y=-0.04, x=0, font=dict(size=11)),
        )

        clicked = plotly_events(
            fig_map,
            click_event=True,
            hover_event=False,
            select_event=False,
            override_height=700,
            key="india_state_map"
        )

        if clicked:
            clicked_state = clicked[0].get("location")
            if clicked_state is None:
                clicked_state = clicked[0].get("hovertext")

            if clicked_state:
                # Match the clicked GeoJSON state to the dataset state spelling.
                state_lookup = {
                    clean_name(value): value
                    for value in df["State_Name"].dropna().unique()
                }
                matched_state = state_lookup.get(clean_name(clicked_state))
                if matched_state:
                    show_state_popup(matched_state, winners, all_candidates)
                else:
                    st.info("That state does not have matching records in the selected year.")

except Exception as error:
    st.error("The interactive India map could not be loaded.")
    st.caption(f"Map detail: {error}")

st.markdown("---")

# ---------------------------------------------------------
# CHARTS
# ---------------------------------------------------------
st.markdown('<div class="section-eyebrow">Election patterns</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">The story behind the results</div>', unsafe_allow_html=True)

left, right = st.columns(2)

with left:
    party_votes = (
        all_candidates.groupby("Party", as_index=False)["Votes"]
        .sum()
        .sort_values("Votes", ascending=False)
        .head(10)
    )
    fig_party = px.bar(
        party_votes.sort_values("Votes"),
        x="Votes", y="Party", orientation="h",
        title="Top parties by total votes",
        color="Party",
        color_discrete_sequence=[
            "#8b5cf6","#10b981","#06b6d4","#ec4899",
            "#f59e0b","#3b82f6","#14b8a6","#f97316"
        ]
    )
    fig_party.update_layout(
        template="plotly_dark",
        height=430,
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10,r=10,t=55,b=10)
    )
    st.plotly_chart(fig_party, width="stretch")

with right:
    turnout_state = (
        winners.groupby("State_Name", as_index=False)["Turnout_Percentage"]
        .mean()
        .dropna()
        .sort_values("Turnout_Percentage", ascending=False)
        .head(12)
    )
    fig_turnout = px.bar(
        turnout_state.sort_values("Turnout_Percentage"),
        x="Turnout_Percentage", y="State_Name",
        orientation="h",
        title="States by average turnout",
        color="Turnout_Percentage",
        color_continuous_scale=["#312e81","#8b5cf6","#34d399"]
    )
    fig_turnout.update_layout(
        template="plotly_dark",
        height=430,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False,
        margin=dict(l=10,r=10,t=55,b=10)
    )
    st.plotly_chart(fig_turnout, width="stretch")

left2, right2 = st.columns(2)

with left2:
    year_party = (
        df.groupby(["Year", "Party"], as_index=False)["Votes"]
        .sum()
    )
    top_parties = (
        year_party.groupby("Party")["Votes"].sum()
        .nlargest(6).index.tolist()
    )
    trend = year_party[year_party["Party"].isin(top_parties)]
    fig_trend = px.line(
        trend, x="Year", y="Votes", color="Party",
        title="Major party vote trends across elections",
        markers=True,
        color_discrete_sequence=["#a78bfa","#34d399","#22d3ee","#f472b6","#fbbf24","#818cf8"]
    )
    fig_trend.update_layout(
        template="plotly_dark",
        height=430,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10,r=10,t=55,b=10)
    )
    st.plotly_chart(fig_trend, width="stretch")

with right2:
    close = winners[winners["Margin"].notna()].copy()
    close = close[close["Margin"] > 0].nsmallest(10, "Margin")
    fig_close = px.bar(
        close.sort_values("Margin", ascending=False),
        x="Margin", y="Constituency_Name",
        orientation="h",
        color="Margin",
        color_continuous_scale=["#ec4899","#8b5cf6","#06b6d4"],
        title="Closest constituency contests"
    )
    fig_close.update_layout(
        template="plotly_dark",
        height=430,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False,
        margin=dict(l=10,r=10,t=55,b=10)
    )
    st.plotly_chart(fig_close, width="stretch")

# ---------------------------------------------------------
# WINNERS TABLE
# ---------------------------------------------------------
st.markdown("---")
st.markdown('<div class="section-eyebrow">The people who won</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Constituency winners</div>', unsafe_allow_html=True)

table_cols = [
    col for col in [
        "Year", "State_Name", "Constituency_Name", "Candidate",
        "Party", "Votes", "Vote_Share_Percentage", "Margin"
    ] if col in winners.columns
]

st.dataframe(
    winners[table_cols].sort_values("Votes", ascending=False),
    width="stretch",
    hide_index=True,
    height=430
)

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("""
<hr>
<div style="text-align:center;padding:22px 0 5px 0;">
    <div style="font-family:'Space Grotesk';font-size:20px;font-weight:800;">
        JAN<span style="color:#34d399;">DRISHTI</span> ANALYTICS
    </div>
    <div style="color:#94a3b8;font-size:12px;margin-top:8px;">
        Historical election data • Interactive insights • Built with Python and Streamlit
    </div>
    <div style="color:#64748b;font-size:11px;margin-top:7px;">
        Data source: TCPD / Lok Dhaba. Historical results are not a direct measure of individual voter sentiment.
        Parliament photograph: Pinakpani, Wikimedia Commons, CC BY-SA 4.0.
    </div>
</div>
""", unsafe_allow_html=True)
