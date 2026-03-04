from pathlib import Path
import sys

import streamlit as st


SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from charts.story_charts import chart_attacking_form, chart_change_quadrant, chart_season_overview
from utils.data import build_team_data, load_matches


st.set_page_config(page_title="Premier League Story", page_icon="⚽", layout="wide")


@st.cache_data
def get_matches_cached():
    return load_matches()


@st.cache_data
def get_team_data_cached(matches):
    return build_team_data(matches)


def render_story() -> None:
    matches = get_matches_cached()
    team_df, standings, comparison = get_team_data_cached(matches)

    st.title("Premier League in Two Seasons: Continuity at the Top, Chaos Below")
    st.caption(
        "A narrative visual story using English Premier League match data for 2023-24 and 2024-25."
    )

    st.markdown(
        """
        **Central question:** did the league hierarchy stay stable from one season to the next,
        or did team performance dynamics shift in meaningful ways?

        This story combines league-table outcomes with matchweek-level attacking patterns to show
        where stability ended and volatility began.
        """
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total matches", f"{len(matches):,}")
    col2.metric("Team-seasons analyzed", f"{len(standings):,}")
    col3.metric("Unique clubs", f"{standings['Team'].nunique():,}")

    st.subheader("1) League outcomes: similar shape, different winners")
    st.write(
        "Select teams in the charts to trace their ranking movement and compare any metric across the two seasons."
    )
    st.altair_chart(chart_season_overview(standings), use_container_width=True)

    top_risers = comparison.sort_values("Rank_Change", ascending=False).head(5)[
        ["Team", "Rank_2324", "Rank_2425", "Rank_Change", "Points_Change"]
    ]
    top_fallers = comparison.sort_values("Rank_Change", ascending=True).head(5)[
        ["Team", "Rank_2324", "Rank_2425", "Rank_Change", "Points_Change"]
    ]

    left, right = st.columns(2)
    with left:
        st.markdown("**Biggest risers (rank improvement)**")
        st.dataframe(top_risers, hide_index=True, use_container_width=True)
    with right:
        st.markdown("**Biggest fallers (rank decline)**")
        st.dataframe(top_fallers, hide_index=True, use_container_width=True)

    st.subheader("2) Matchweek dynamics: where form diverges")
    st.write(
        "Click a team to highlight it. Switch between goals, shots, shots on target, corners, and fouls."
    )
    st.altair_chart(chart_attacking_form(team_df), use_container_width=True)

    st.subheader("3) Performance shift map")
    st.write(
        "Teams in the top-right quadrant improved both points and goal difference; bottom-left teams regressed on both."
    )
    st.altair_chart(chart_change_quadrant(comparison), use_container_width=True)

    st.markdown(
        """
        ### Takeaway
        The two-season view suggests a mixed league narrative:
        - **Partial continuity** among top contenders.
        - **Strong volatility** in upper-mid and lower-table outcomes.
        - **Form trajectories** that often split by venue and match period, not just final rank.

        That is the core story: final standings tell only part of the season-to-season change.
        """
    )


if __name__ == "__main__":
    render_story()