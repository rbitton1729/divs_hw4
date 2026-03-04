import pandas as pd


def load_matches() -> pd.DataFrame:
    df_2324 = pd.read_csv("data/PL-season-2324.csv")
    df_2425 = pd.read_csv("data/PL-season-2425.csv")

    df_2324["Season"] = "2023-24"
    df_2425["Season"] = "2024-25"

    df = pd.concat([df_2324, df_2425], ignore_index=True)
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
    df["Matchweek"] = df.groupby("Season")["Date"].rank(method="dense").astype(int)
    return df


def match_to_team_rows(row: pd.Series) -> tuple[dict, dict]:
    season = row["Season"]
    date = row["Date"]
    matchweek = row["Matchweek"]
    full_time_result = row["FTR"]

    home = {
        "Season": season,
        "Date": date,
        "Matchweek": matchweek,
        "Team": row["HomeTeam"],
        "Opponent": row["AwayTeam"],
        "Venue": "Home",
        "GF": row["FTHG"],
        "GA": row["FTAG"],
        "Shots": row["HS"],
        "ShotsOT": row["HST"],
        "Corners": row["HC"],
        "Fouls": row["HF"],
        "Result": "W" if full_time_result == "H" else ("L" if full_time_result == "A" else "D"),
        "Points": 3 if full_time_result == "H" else (0 if full_time_result == "A" else 1),
    }

    away = {
        "Season": season,
        "Date": date,
        "Matchweek": matchweek,
        "Team": row["AwayTeam"],
        "Opponent": row["HomeTeam"],
        "Venue": "Away",
        "GF": row["FTAG"],
        "GA": row["FTHG"],
        "Shots": row["AS"],
        "ShotsOT": row["AST"],
        "Corners": row["AC"],
        "Fouls": row["AF"],
        "Result": "W" if full_time_result == "A" else ("L" if full_time_result == "H" else "D"),
        "Points": 3 if full_time_result == "A" else (0 if full_time_result == "H" else 1),
    }

    return home, away


def build_team_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rows = []
    for _, row in df.iterrows():
        home, away = match_to_team_rows(row)
        rows.extend([home, away])

    team_df = pd.DataFrame(rows)
    team_df["GD"] = team_df["GF"] - team_df["GA"]

    standings = (
        team_df.groupby(["Season", "Team"])
        .agg(
            Played=("Points", "count"),
            Wins=("Result", lambda x: (x == "W").sum()),
            Draws=("Result", lambda x: (x == "D").sum()),
            Losses=("Result", lambda x: (x == "L").sum()),
            GF=("GF", "sum"),
            GA=("GA", "sum"),
            GD=("GD", "sum"),
            Points=("Points", "sum"),
        )
        .reset_index()
        .sort_values(["Season", "Points", "GD", "GF"], ascending=[True, False, False, False])
    )

    standings["Rank"] = standings.groupby("Season")["Points"].rank(method="first", ascending=False).astype(int)

    comparison = (
        standings.pivot(index="Team", columns="Season", values=["Rank", "Points", "GD"]).dropna().reset_index()
    )
    comparison.columns = [
        "Team",
        "Rank_2324",
        "Rank_2425",
        "Points_2324",
        "Points_2425",
        "GD_2324",
        "GD_2425",
    ]
    comparison["Rank_Change"] = comparison["Rank_2324"] - comparison["Rank_2425"]
    comparison["Points_Change"] = comparison["Points_2425"] - comparison["Points_2324"]
    comparison["GD_Change"] = comparison["GD_2425"] - comparison["GD_2324"]

    return team_df, standings, comparison