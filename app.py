"""Streamlit front end. Run with: streamlit run app.py"""
import random
from datetime import date

import numpy as np
import pandas as pd
import streamlit as st

from src.optimise import leader_bonus, optimise
from src.rates import all_scores, load_history, load_players
from src.simulate import build_samplers, draw, percentile, simulate
from src.ui import team_page

ZIP = "data/raw/tests_male_json.zip"
CHANCES = "data/manual/availability.csv"
ESTIMATES = "data/processed/estimates.csv"
CUTOFF = date(2027, 1, 3)


@st.cache_resource(show_spinner="Reading match data...")
def load_samplers():
    players = load_players()
    own, pools = build_samplers(players, load_history(ZIP, players, CUTOFF), CUTOFF)
    scores = all_scores(ZIP, CUTOFF)
    return own, {c: (scores, [1] * len(scores)) for c in pools}


st.set_page_config(page_title="TESTAMENT team picker", layout="wide")
st.title("TESTAMENT: team picker")
st.caption("South Africa v England, 3rd Test. Edit the chances and the team updates.")

table = pd.read_csv(ESTIMATES).merge(pd.read_csv(CHANCES), on="player")
table["played_test2"] = table["played_test2"].astype(bool)

edited = st.data_editor(
    table,
    hide_index=True,
    disabled=["player", "team", "category", "matches", "estimate"],
    column_config={"p_play": st.column_config.NumberColumn(min_value=0.0, max_value=1.0, step=0.05)},
)

if st.button("Save chances"):
    out = edited[["player", "p_play", "played_test2", "note"]].copy()
    out["played_test2"] = out["played_test2"].astype(int)
    out.to_csv(CHANCES, index=False)
    st.success("Saved")

if edited["p_play"].isna().any():
    st.error("Every player needs a chance between 0 and 1.")
    st.stop()

players = [{"name": r.player, "team": r.team, "category": r.category, "mu": r.estimate,
            "p": r.p_play, "played_test2": r.played_test2} for r in edited.itertuples()]
try:
    team = optimise(players)
except RuntimeError as error:
    st.error(str(error))
    st.stop()

by_name = {p["name"]: p for p in team["xi"]}
names = list(by_name)
left, right = st.columns(2)
captain = left.selectbox("Captain", names, index=names.index(team["captain"]["name"]))
others = [n for n in names if n != captain]
default = team["vice"]["name"] if team["vice"]["name"] != captain else team["captain"]["name"]
vice = right.selectbox("Vice-captain", others, index=others.index(default))
team["captain"], team["vice"] = by_name[captain], by_name[vice]

expected = (sum(p["p"] * p["mu"] for p in team["xi"])
            + leader_bonus(team["captain"], team["vice"])
            + sum(25 * p["p"] for p in team["bench"]))
st.iframe(team_page(team, expected), height=900)

st.subheader("Risk")
own, pools = load_samplers()
totals = simulate(team, own, pools)
for column, label, share in zip(st.columns(3), ["Low (10%)", "Median", "High (90%)"], [0.1, 0.5, 0.9]):
    column.metric(label, f"{percentile(totals, share):.0f}")

counts, edges = np.histogram(totals, bins=30)
st.bar_chart(pd.DataFrame({"Total points": edges[:-1].round(), "Simulated matches": counts}),
             x="Total points", y="Simulated matches")

rng = random.Random(2)
rows = []
for name in names:
    scores = sorted(draw(name, own, pools, rng) for _ in range(5000))
    rows.append({"player": name, "low": percentile(scores, 0.1),
                 "median": percentile(scores, 0.5), "high": percentile(scores, 0.9)})
st.write("Range for each player, if he plays")
st.dataframe(pd.DataFrame(rows), hide_index=True)