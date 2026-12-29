# Jandrishti-analytics
# Jan Drishti Analytics

A state-wise dashboard of Indian election results.

**Live dashboard:** https://patil-data.github.io/Jandrishti-analytics/

## What you can do
- View India on a map, coloured by leading party, by state or by turnout
- Switch between Lok Sabha and Assembly elections
- Click a state to see seats by party, vote share, turnout trend, candidates by gender and closest contests
- Pick older election years for any state

## A few numbers (Lok Sabha 2019)
- BJP won 303 of 543 seats; INC won 52
- 14.4% of winners were women

## Data
- Files: `data/All_States_GE.csv.gz` and `data/All_States_AE.csv.gz` (TCPD column format)
- Lok Sabha: 1962 to 2019. Assembly: 1961 to 2023 (the latest year differs by state)
- **The 2024 Lok Sabha election and later Assembly results are not included**

## How the numbers are worked out
- By-elections are removed (`Poll_No` must be 0)
- Turnout is the simple average of constituency turnout, not weighted by voters
- Renamed states are joined (Mysore to Karnataka, Madras to Tamil Nadu)
- Older years follow the state borders of that time
- Ladakh is counted inside Jammu and Kashmir

## Run it yourself
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files
| File | Purpose |
|---|---|
| `app.py` | Reads the data, summarises it and shows the dashboard in Streamlit |
| `dashboard/template.html` | Page layout and charts |
| `dashboard/map.json` | State shapes for the map |
| `index.html` | Ready-made page for GitHub Pages (data is built in) |

`index.html` does not update by itself when the data files change.

## Credits
- Map boundaries: [udit-001/india-maps-data](https://github.com/udit-001/india-maps-data)
