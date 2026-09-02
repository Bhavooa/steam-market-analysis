"""Module 1: does genre saturation predict revenue decay?

Genre saturation = how many apps in data/raw share a genre.
Revenue decay proxy = ccu (current concurrent players) as a share of
owners_mid — how much of the owner base is still actively playing right
now. SteamSpy no longer exposes average_forever/average_2weeks (checked:
zero across every app, not just bulk pages), so this is a snapshot
engagement rate, not decay over time.

Raw ccu/owners_mid is compressed near 1.0 for every game (lifetime
owners dwarfs concurrent players even for healthy games), so it barely
discriminates. decay is instead the app's percentile rank of engagement
rate, inverted — this spreads the metric across the full 0-1 range and
measures "how active is this game relative to the rest of the dataset,"
not an absolute fraction.

genres_page0.json was fetched before fetch_app_details forced l=english,
so some entries have localized genre names (Chinese/Russian/Spanish).
GENRE_TRANSLATIONS below normalizes the ones observed in that file;
re-fetching would make this map unnecessary.
"""

import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

GENRE_TRANSLATIONS = {
    "角色扮演": "RPG",
    "动作": "Action",
    "冒险": "Adventure",
    "独立": "Indie",
    "休闲": "Casual",
    "模拟": "Simulation",
    "照片编辑": "Photo Editing",
    "实用工具": "Utilities",
    "动画制作和建模": "Animation & Modeling",
    "设计和插画": "Design & Illustration",
    "Acceso anticipado": "Early Access",
    "Экшены": "Action",
    "Ранний доступ": "Early Access",
    "Simuladores": "Simulation",
    "Rol": "RPG",
}


def owners_midpoint(owners_range: str) -> float:
    low, high = owners_range.split("..")
    return (int(low.replace(",", "")) + int(high.replace(",", ""))) / 2


def load_dataset() -> pd.DataFrame:
    steamspy = json.loads((RAW_DIR / "steamspy_page0.json").read_text())
    genres = json.loads((RAW_DIR / "genres_page0.json").read_text())

    rows = []
    for appid, s in steamspy.items():
        detail = genres.get(appid, {}).get(appid, {})
        if not detail.get("success"):
            continue
        genre_list = [
            GENRE_TRANSLATIONS.get(g["description"], g["description"])
            for g in detail["data"].get("genres", [])
        ]
        if not genre_list:
            continue

        owners_mid = owners_midpoint(s["owners"])
        ccu = s["ccu"]
        engagement_rate = ccu / owners_mid if owners_mid > 0 else None

        rows.append(
            {
                "appid": appid,
                "name": s["name"],
                "owners_mid": owners_mid,
                "price": int(s["price"]) / 100,
                "ccu": ccu,
                "engagement_rate": engagement_rate,
                "genres": genre_list,
            }
        )

    df = pd.DataFrame(rows)
    df["decay"] = 1 - df["engagement_rate"].rank(pct=True)
    return df


def genre_saturation_vs_decay(df: pd.DataFrame) -> pd.DataFrame:
    exploded = df.explode("genres").rename(columns={"genres": "genre"})
    exploded = exploded.dropna(subset=["decay"])

    by_genre = exploded.groupby("genre").agg(
        n_apps=("appid", "count"),
        mean_decay=("decay", "mean"),
        mean_owners=("owners_mid", "mean"),
    )
    return by_genre.sort_values("n_apps", ascending=False)


if __name__ == "__main__":
    df = load_dataset()
    print(f"loaded {len(df)} apps with genre data")

    by_genre = genre_saturation_vs_decay(df)
    print(by_genre)

    corr = by_genre["n_apps"].corr(by_genre["mean_decay"])
    print(f"\ncorrelation (genre saturation vs. mean decay): {corr:.3f}")
