# steam-market-analysis

Question: does genre saturation predict revenue decay for games on Steam?

Data sources: SteamSpy (owner estimates, ccu, price) + Steam Store API (genres/categories).

Decay proxy: SteamSpy no longer exposes real playtime data (`average_forever`/
`average_2weeks` are zeroed for every app), so decay is a percentile-rank
normalization of `ccu / owners_mid` — how active a game is relative to the
rest of the dataset, not literal decay over time.

First pass (1 SteamSpy page, ~1000 top apps by owners): correlation between
genre saturation and mean decay = 0.438. Not yet validated on more than one
page.

## Setup
```
pip install -r requirements.txt
```

## Structure
- `src/fetch_data.py` — pulls SteamSpy + Store API data into `data/raw/`
- `src/analyze.py` — genre saturation vs. decay analysis
- `notebooks/` — exploratory analysis
- `data/raw/`, `data/interim/` — gitignored, populated locally
