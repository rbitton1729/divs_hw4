import altair as alt
import pandas as pd


def chart_season_overview(standings: pd.DataFrame) -> alt.Chart:
    team_sel = alt.selection_point(name="team_sel", fields=["Team"], on="click", toggle=True, empty=True)

    metric_bind = alt.binding_select(options=["Points", "Wins", "Draws", "Losses", "GD", "GF", "GA"], name="Metric: ")
    metric_param = alt.param(name="metric", value="Points", bind=metric_bind)

    team_color = alt.condition(
        team_sel,
        alt.Color("Team:N", scale=alt.Scale(scheme="tableau20"), legend=None),
        alt.value("#d0d0d0"),
    )

    team_opacity = alt.condition(team_sel, alt.value(1.0), alt.value(0.12))
    stroke_width = alt.condition(team_sel, alt.value(2.5), alt.value(1.0))

    bump_line = (
        alt.Chart(standings)
        .mark_line(interpolate="monotone")
        .encode(
            x=alt.X("Season:N", axis=alt.Axis(labelAngle=0), title=None, scale=alt.Scale(paddingOuter=0.55)),
            y=alt.Y(
                "Rank:Q",
                scale=alt.Scale(domain=[0.5, 20.5], reverse=True),
                axis=alt.Axis(values=list(range(1, 21)), title="League Position"),
            ),
            detail="Team:N",
            color=team_color,
            opacity=team_opacity,
            strokeWidth=stroke_width,
        )
    )

    bump_dot = (
        alt.Chart(standings)
        .mark_circle(size=90)
        .encode(
            x=alt.X("Season:N", axis=alt.Axis(labelAngle=0), title=None, scale=alt.Scale(paddingOuter=0.55)),
            y=alt.Y("Rank:Q", scale=alt.Scale(domain=[0.5, 20.5], reverse=True)),
            detail="Team:N",
            color=team_color,
            opacity=team_opacity,
        )
    )

    labels_left = (
        alt.Chart(standings)
        .mark_text(align="right", dx=-10, fontSize=9)
        .encode(
            x="Season:N",
            y=alt.Y("Rank:Q", scale=alt.Scale(domain=[0.5, 20.5], reverse=True)),
            text="Team:N",
            color=team_color,
            opacity=alt.condition(team_sel, alt.value(1.0), alt.value(0.0)),
        )
        .transform_filter(alt.datum.Season == "2023-24")
    )

    labels_right = (
        alt.Chart(standings)
        .mark_text(align="left", dx=10, fontSize=9)
        .encode(
            x="Season:N",
            y=alt.Y("Rank:Q", scale=alt.Scale(domain=[0.5, 20.5], reverse=True)),
            text="Team:N",
            color=team_color,
            opacity=alt.condition(team_sel, alt.value(1.0), alt.value(0.0)),
        )
        .transform_filter(alt.datum.Season == "2024-25")
    )

    bump_chart = (
        (bump_line + bump_dot + labels_left + labels_right)
        .add_params(team_sel)
        .properties(title="League Position by Season", width=230, height=500)
    )

    bar_chart = (
        alt.Chart(standings)
        .mark_bar(stroke="white", strokeWidth=0.4, cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
        .encode(
            x=alt.X(
                "Team:N",
                sort=alt.EncodingSortField(field="value", op="sum", order="descending"),
                axis=alt.Axis(labelAngle=-50, title=None),
            ),
            xOffset=alt.XOffset("Season:N", sort=["2023-24", "2024-25"]),
            y=alt.Y("value:Q", axis=alt.Axis(title="", grid=True)),
            color=alt.Color(
                "Season:N",
                scale=alt.Scale(domain=["2023-24", "2024-25"], range=["#4e79a7", "#f28e2b"]),
            ),
            opacity=team_opacity,
        )
        .transform_fold(fold=["Points", "Wins", "Draws", "Losses", "GD", "GF", "GA"], as_=["Metric", "value"])
        .transform_filter(alt.datum.Metric == metric_param)
        .add_params(metric_param, team_sel)
        .properties(title="Team Performance Comparison", width=620, height=500)
    )

    return (
        alt.hconcat(bump_chart, bar_chart, spacing=35)
        .resolve_scale(color="independent", opacity="independent")
        .properties(title="How much did team outcomes shift between seasons?")
    )


def chart_attacking_form(team_df: pd.DataFrame) -> alt.Chart:
    team_sel = alt.selection_point(name="team_sel", fields=["Team"], on="click", toggle=True, empty=True)
    metric_param = alt.param(
        name="atk_metric",
        value="GF",
        bind=alt.binding_select(options=["GF", "Shots", "ShotsOT", "Corners", "Fouls"], name="Metric: "),
    )
    smooth_param = alt.param(
        name="smooth_mode",
        value="raw",
        bind=alt.binding_radio(options=["raw", "smoothed"], labels=["Raw", "3-game rolling avg"], name="Display: "),
    )

    base = alt.Chart(team_df).transform_fold(
        fold=["GF", "Shots", "ShotsOT", "Corners", "Fouls"], as_=["Metric", "MetricValue"]
    ).transform_filter(
        alt.datum.Metric == metric_param
    ).transform_window(
        rolling_mean="mean(MetricValue)",
        frame=[-2, 0],
        groupby=["Season", "Team", "Venue"],
        sort=[alt.SortField(field="Matchweek")],
    ).transform_calculate(
        value_to_plot="smooth_mode == 'smoothed' ? datum.rolling_mean : datum.MetricValue"
    )

    lines_all = base.mark_line(opacity=0.08, strokeWidth=1).encode(
        x=alt.X("Matchweek:Q", axis=alt.Axis(tickMinStep=1), title="Matchweek"),
        y=alt.Y("value_to_plot:Q", title=""),
        color=alt.Color("Venue:N", scale=alt.Scale(domain=["Home", "Away"], range=["#e15759", "#4e79a7"])),
        detail="Team:N",
    )

    lines_selected = base.mark_line(strokeWidth=2.2).encode(
        x=alt.X("Matchweek:Q", axis=alt.Axis(tickMinStep=1), title="Matchweek"),
        y=alt.Y("value_to_plot:Q", title=""),
        color=alt.Color("Venue:N", scale=alt.Scale(domain=["Home", "Away"], range=["#e15759", "#4e79a7"])),
        detail="Team:N",
        opacity=alt.condition(team_sel, alt.value(0.9), alt.value(0.0)),
    )

    points_selected = base.mark_circle(size=40).encode(
        x="Matchweek:Q",
        y="value_to_plot:Q",
        color=alt.Color("Venue:N", scale=alt.Scale(domain=["Home", "Away"], range=["#e15759", "#4e79a7"])),
        detail="Team:N",
        opacity=alt.condition(team_sel, alt.value(0.85), alt.value(0.0)),
    )

    layered = (
        alt.layer(lines_all, lines_selected, points_selected)
        .add_params(metric_param, smooth_param, team_sel)
        .resolve_scale(y="shared")
        .properties(width=470, height=380)
    )

    return layered.facet(column=alt.Column("Season:N", title=None)).properties(
        title="Where did attacking form move the most over time?"
    )


def chart_change_quadrant(comparison: pd.DataFrame) -> alt.Chart:
    scatter = (
        alt.Chart(comparison)
        .mark_circle(size=130)
        .encode(
            x=alt.X("Points_Change:Q", title="Points Change (2024-25 minus 2023-24)"),
            y=alt.Y("GD_Change:Q", title="Goal Difference Change"),
            color=alt.Color("Rank_Change:Q", title="Places Gained", scale=alt.Scale(scheme="redblue", reverse=True)),
            tooltip=[
                "Team:N",
                alt.Tooltip("Rank_2324:Q", title="Rank 2023-24"),
                alt.Tooltip("Rank_2425:Q", title="Rank 2024-25"),
                alt.Tooltip("Points_Change:Q", title="Points Δ"),
                alt.Tooltip("GD_Change:Q", title="GD Δ"),
            ],
        )
    )

    labels = scatter.mark_text(align="left", baseline="middle", dx=8, fontSize=10).encode(text="Team:N")

    x_rule = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(strokeDash=[5, 5]).encode(x="x:Q")
    y_rule = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(strokeDash=[5, 5]).encode(y="y:Q")

    return (x_rule + y_rule + scatter + labels).properties(height=500)