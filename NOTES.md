# Notes

## 2026-09-02

**My calls:**
- Picked SteamSpy + Steam Store API for Module 1 data (over scraping/official Web API alone) — SteamSpy gives owner estimates as a revenue proxy, Store API gives clean genre/category metadata.
- Split the multi-domain (game/movie/TV/work) decision-assistant idea off as its own separate project; kept Module 2 here scoped to "recommend 3 games from the user's Steam library based on mood," using `GetOwnedGames` (public profile, no OAuth) with manual-profile as a fallback if privacy settings block it.
- Abandoned the `average_forever`/`average_2weeks` playtime-decay proxy after confirming SteamSpy zeroes those fields for every app, not just bulk pages — a real data-source dead end, not a code bug.
- Replaced it with `ccu / owners_mid` (concurrent players vs. lifetime owners) as an engagement proxy, then found the raw ratio compressed near 1.0 for virtually every app (lifetime owners always dwarf concurrent players) — switched to a percentile-rank-normalized decay metric so genres actually differentiate.
- Fixed a Store API locale bug (genre names came back in Chinese/Russian/Spanish depending on IP/region) by forcing `l=english` on future fetches, plus a translation map to normalize the already-downloaded data without re-fetching.
- Cut Module 2 (mood-based game recommender) from this repo entirely — user is building an equivalent elsewhere. README rewritten to describe only the Module 1 pipeline as it actually exists (no more TBDs), and `.env.example` removed since nothing left in this repo needs a Steam API key.

**Open:**
- Current correlation (0.438, genre saturation vs. decay) is from one SteamSpy page (~1000 top apps by owners) — not yet validated against more pages or the full catalog.
- Genre fetch loop hit Store API rate limits (109/1000) at 1 req/sec; retrying at 1.5s worked, but pulling more pages may need further backoff tuning.
