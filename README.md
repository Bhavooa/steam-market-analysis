# steam-market-analysis

## Module 1: Genre saturation vs. revenue decay
Question: does genre saturation predict revenue decay for games on Steam?

Hypothesis: TBD once initial data is pulled.

Data source: TBD — deciding between Steam Web API, SteamSpy, and store/market page scraping.

## Module 2: Mood-based game recommender
Given a mood/desire input, recommend 3 games.

Approach: TBD — likely matches mood text against game tags/descriptions
(shares the same underlying Steam metadata pulled for Module 1).

## Setup
```
pip install -r requirements.txt
cp .env.example .env  # fill in any API keys
```

## Structure
- `src/` — fetch and analysis code
- `notebooks/` — exploratory analysis
- `data/raw/`, `data/interim/` — gitignored, populated locally
