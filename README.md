# TESTAMENT: Fantasy Cricket Team Optimiser

Picks a fantasy team for South Africa v England, 3rd Test (Newlands, 3–7 January 2027), built for TESTAMENT by Polygon, IIT Guwahati.

## What it does

1. **Scores** every men's Test in the Cricsheet data with the competition's rules.
2. **Estimates** each player's points per match, weighting recent matches and pulling short records towards the all-player average.
3. **Sets chances of playing** from past line-ups, then lets you adjust them for team news.
4. **Optimises** the XI, bench, captain and vice-captain with an integer program.
5. **Simulates** 20,000 outcomes to show the likely score range.
6. **Displays** it all in a Streamlit app.

## Backtest

Settings were chosen on 2019–2023 and checked on 2,712 unseen player-matches from 2024 onwards.

| Method | RMSE (lower is better) |
|---|---|
| **This project** | **82.72** |
| Same value for everyone | 83.45 |
| Career average | 86.12 |
| Last 5 matches | 89.97 |

The gain is small: single-match performance is very hard to predict.

## Setup (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Download **Test matches → JSON** from [Cricsheet](https://cricsheet.org/downloads/) and save it as `data/raw/tests_male_json.zip`.

## Run

```powershell
python -m src.rates data/raw/tests_male_json.zip 2027-01-03
python -m src.selection data/raw/tests_male_json.zip
python -m src.optimise
python -m src.simulate data/raw/tests_male_json.zip 2027-01-03
streamlit run app.py
```

`selection` will not overwrite an existing `availability.csv`, so manual edits are safe.

Other commands: `python -m pytest` (tests) and `python -m src.backtest data/raw/tests_male_json.zip` (backtest).

## Project layout

```
app.py              Streamlit app
src/
  scoring.py        competition scoring rules
  ingest.py         Cricsheet match parser
  rates.py          points estimates
  selection.py      starting chances of playing
  optimise.py       integer program
  simulate.py       Monte Carlo simulation
  backtest.py       comparison with simpler methods
  ui.py             HTML, CSS and JavaScript for the app
data/manual/        player list and playing chances
tests/              automated tests
```

## Limitations

- Chances of playing rely partly on personal judgement.
- Pitch, weather and venue effects are not modelled.
- Players are simulated independently.
- Only Test matches are used, so newcomers have little history.

## Credits

Match data from [Cricsheet](https://cricsheet.org), under the ODC-BY licence.