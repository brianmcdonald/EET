import marimo

__generated_with = "0.18.3"
app = marimo.App(width="full")


@app.cell
def _():
    import marimo as mo
    import polars as pl
    import altair as alt
    import geopandas as gpd
    import sqlite3
    import json
    from shapely.geometry import Point, LineString
    from datetime import datetime, timedelta
    from pathlib import Path
    return mo, pl, alt, gpd, sqlite3, json, Point, LineString, datetime, timedelta, Path


@app.cell
def _(mo):
    mo.md(
        """
        # Emergency Event Tracking Dashboard

        Real-time analytics for emergency displacement events and population movements.
        """
    )
    return


@app.cell
def _(Path, sqlite3, pl):
    # Load data from SQLite database
    db_path = Path(__file__).parent / "events.db"

    def load_events():
        if not db_path.exists():
            return pl.DataFrame(), pl.DataFrame()

        conn = sqlite3.connect(db_path)

        # Load events
        cursor = conn.execute("""
            SELECT
                id, country, email, event_start, event_end,
                event_type, triggers, displacement_type, priority_need_1, priority_need_2,
                priority_need_3, narrative_summary, created_at
            FROM events
            ORDER BY event_start DESC
        """)
        columns = [desc[0] for desc in cursor.description]
        events_data = cursor.fetchall()
        events_df = pl.DataFrame(events_data, schema=columns, orient="row") if events_data else pl.DataFrame()

        # Load movements
        cursor = conn.execute("""
            SELECT
                m.id, m.event_id, m.from_lat, m.from_lon,
                m.to_lat, m.to_lon, m.individuals,
                e.country, e.event_type
            FROM movements m
            JOIN events e ON m.event_id = e.id
        """)
        columns = [desc[0] for desc in cursor.description]
        movements_data = cursor.fetchall()
        movements_df = pl.DataFrame(movements_data, schema=columns, orient="row") if movements_data else pl.DataFrame()

        conn.close()
        return events_df, movements_df

    events_df, movements_df = load_events()

    # Convert date columns and calculate aggregates
    if events_df.height > 0:
        events_df = events_df.with_columns([
            pl.col("event_start").str.to_date(),
            pl.col("event_end").str.to_date(),
        ])

        # Calculate movement aggregates per event
        if movements_df.height > 0:
            movement_stats = movements_df.group_by("event_id").agg([
                pl.col("individuals").sum().alias("total_individuals"),
                pl.len().alias("movement_count"),
            ])
            events_df = events_df.join(movement_stats, left_on="id", right_on="event_id", how="left")
            events_df = events_df.with_columns([
                pl.col("total_individuals").fill_null(0),
                pl.col("movement_count").fill_null(0),
            ])
        else:
            events_df = events_df.with_columns([
                pl.lit(0).alias("total_individuals"),
                pl.lit(0).alias("movement_count"),
            ])

    return events_df, movements_df


@app.cell
def _(events_df, mo, datetime, timedelta, json):
    # Interactive filters
    if events_df.height > 0:
        min_date = events_df["event_start"].min()
        max_date = events_df["event_end"].max()
        countries = sorted(events_df["country"].unique().to_list())
        event_types = sorted(events_df["event_type"].unique().to_list())
        # Extract unique triggers from JSON arrays
        _all_triggers = set()
        for _triggers_json in events_df["triggers"].to_list():
            if _triggers_json:
                try:
                    _triggers_list = json.loads(_triggers_json)
                    _all_triggers.update(_triggers_list)
                except (json.JSONDecodeError, TypeError):
                    pass
        triggers = sorted(_all_triggers)
    else:
        min_date = (datetime.now() - timedelta(days=365)).date()
        max_date = datetime.now().date()
        countries = []
        event_types = []
        triggers = []

    date_start = mo.ui.date(
        value=min_date,
        label="Start Date",
    )
    date_end = mo.ui.date(
        value=max_date,
        label="End Date",
    )
    country_filter = mo.ui.dropdown(
        options={"All Countries": None, **{c: c for c in countries}},
        value=None,
        label="Country",
    )
    event_type_filter = mo.ui.dropdown(
        options={"All Types": None, **{t: t for t in event_types}},
        value=None,
        label="Event Type",
    )
    trigger_filter = mo.ui.dropdown(
        options={"All Triggers": None, **{t: t for t in triggers}},
        value=None,
        label="Trigger",
    )

    mo.hstack(
        [date_start, date_end, country_filter, event_type_filter, trigger_filter],
        justify="start",
        gap=1,
    )
    return date_start, date_end, country_filter, event_type_filter, trigger_filter


@app.cell
def _(events_df, movements_df, date_start, date_end, country_filter, event_type_filter, trigger_filter, pl):
    # Apply filters
    if events_df.height > 0:
        filtered_df = events_df

        # Date filters
        if date_start.value:
            filtered_df = filtered_df.filter(pl.col("event_start") >= date_start.value)
        if date_end.value:
            filtered_df = filtered_df.filter(pl.col("event_end") <= date_end.value)

        # Dropdown filters
        if country_filter.value:
            filtered_df = filtered_df.filter(pl.col("country") == country_filter.value)
        if event_type_filter.value:
            filtered_df = filtered_df.filter(pl.col("event_type") == event_type_filter.value)
        if trigger_filter.value:
            # Filter by checking if the trigger is in the JSON array
            filtered_df = filtered_df.filter(pl.col("triggers").str.contains(trigger_filter.value))

        # Filter movements to match filtered events
        filtered_event_ids = filtered_df["id"].to_list()
        if movements_df.height > 0:
            filtered_movements = movements_df.filter(pl.col("event_id").is_in(filtered_event_ids))
        else:
            filtered_movements = pl.DataFrame()
    else:
        filtered_df = pl.DataFrame()
        filtered_movements = pl.DataFrame()
    return filtered_df, filtered_movements


@app.cell
def _(filtered_df, mo):
    # Summary statistics cards
    if filtered_df.height > 0:
        total_events = filtered_df.height
        total_individuals = int(filtered_df["total_individuals"].sum())
        total_movements = int(filtered_df["movement_count"].sum())
        unique_countries = filtered_df["country"].n_unique()

        stats_display = mo.hstack(
            [
                mo.stat(
                    value=f"{total_events:,}",
                    label="Total Events",
                ),
                mo.stat(
                    value=f"{total_individuals:,}",
                    label="Individuals Affected",
                ),
                mo.stat(
                    value=f"{total_movements:,}",
                    label="Total Movements",
                ),
                mo.stat(
                    value=f"{unique_countries}",
                    label="Countries",
                ),
            ],
            justify="space-around",
            gap=2,
        )
    else:
        stats_display = mo.callout(
            "No events recorded yet. Submit an event via the frontend to see data here.",
            kind="info",
        )
    stats_display
    return


@app.cell
def _(filtered_movements, gpd, Point, LineString):
    # Create movement geodataframes for map
    if filtered_movements.height > 0:
        _origins = []
        _destinations = []
        _lines = []

        for _m in filtered_movements.iter_rows(named=True):
            _from_point = Point(_m["from_lon"], _m["from_lat"])
            _to_point = Point(_m["to_lon"], _m["to_lat"])
            _line = LineString([_from_point, _to_point])

            _origins.append({
                "geometry": _from_point,
                "type": "Origin",
                "individuals": _m["individuals"],
                "country": _m["country"],
                "event_type": _m["event_type"],
            })
            _destinations.append({
                "geometry": _to_point,
                "type": "Destination",
                "individuals": _m["individuals"],
                "country": _m["country"],
                "event_type": _m["event_type"],
            })
            _lines.append({
                "geometry": _line,
                "individuals": _m["individuals"],
                "country": _m["country"],
                "event_type": _m["event_type"],
            })

        origins_gdf = gpd.GeoDataFrame(_origins, crs="EPSG:4326")
        destinations_gdf = gpd.GeoDataFrame(_destinations, crs="EPSG:4326")
        lines_gdf = gpd.GeoDataFrame(_lines, crs="EPSG:4326")
        has_geo_data = True
    else:
        origins_gdf = None
        destinations_gdf = None
        lines_gdf = None
        has_geo_data = False
    return origins_gdf, destinations_gdf, lines_gdf, has_geo_data


@app.cell
def _(origins_gdf, destinations_gdf, lines_gdf, has_geo_data, mo):
    # Lonboard map visualization
    if has_geo_data:
        from lonboard import Map, ScatterplotLayer, PathLayer

        # Origin points (blue)
        origin_layer = ScatterplotLayer.from_geopandas(
            origins_gdf,
            get_fill_color=[66, 135, 245, 200],
            get_radius=origins_gdf["individuals"].values * 50 + 1000,
            radius_min_pixels=5,
            radius_max_pixels=50,
            pickable=True,
        )

        # Destination points (green)
        dest_layer = ScatterplotLayer.from_geopandas(
            destinations_gdf,
            get_fill_color=[76, 175, 80, 200],
            get_radius=destinations_gdf["individuals"].values * 50 + 1000,
            radius_min_pixels=5,
            radius_max_pixels=50,
            pickable=True,
        )

        # Movement paths (orange)
        path_layer = PathLayer.from_geopandas(
            lines_gdf,
            get_color=[255, 152, 0, 180],
            get_width=lines_gdf["individuals"].values * 5 + 100,
            width_min_pixels=2,
            width_max_pixels=20,
            pickable=True,
        )

        # Calculate map center
        _all_points = list(origins_gdf.geometry) + list(destinations_gdf.geometry)
        _center_lon = sum(p.x for p in _all_points) / len(_all_points)
        _center_lat = sum(p.y for p in _all_points) / len(_all_points)

        movement_map = Map(
            layers=[path_layer, origin_layer, dest_layer],
            view_state={"longitude": _center_lon, "latitude": _center_lat, "zoom": 4},
        )

        map_display = mo.vstack([
            mo.md("### Movement Map"),
            mo.md("🔵 Origins | 🟢 Destinations | 🟠 Movement paths (size = individuals)"),
            movement_map,
        ])
    else:
        map_display = mo.callout(
            "No movement data available to display on map.",
            kind="info",
        )
    map_display
    return


@app.cell
def _(filtered_df, alt):
    # Bar chart: Events by Type
    if filtered_df.height > 0:
        _type_counts = filtered_df.group_by("event_type").len().rename({"len": "count"})

        type_chart = alt.Chart(alt.Data(values=[
            {"event_type": t, "count": c}
            for t, c in zip(_type_counts["event_type"].to_list(), _type_counts["count"].to_list())
        ])).mark_bar().encode(
            x=alt.X("event_type:N", title="Event Type", sort="-y"),
            y=alt.Y("count:Q", title="Count"),
            color=alt.Color("event_type:N", legend=None),
            tooltip=[alt.Tooltip("event_type:N", title="Event Type"), alt.Tooltip("count:Q", title="Count")],
        ).properties(
            title="Events by Type",
            width="container",
            height=250,
        )
    else:
        type_chart = None
    return (type_chart,)


@app.cell
def _(filtered_df, alt, json, pl):
    # Bar chart: Events by Trigger (handles JSON array of triggers)
    if filtered_df.height > 0:
        # Flatten triggers from JSON arrays
        _all_triggers = []
        for _triggers_json in filtered_df["triggers"].to_list():
            if _triggers_json:
                try:
                    _triggers_list = json.loads(_triggers_json)
                    _all_triggers.extend(_triggers_list)
                except (json.JSONDecodeError, TypeError):
                    pass

        if _all_triggers:
            _triggers_df = pl.DataFrame({"trigger": _all_triggers})
            _trigger_counts = _triggers_df.group_by("trigger").len().rename({"len": "count"})

            trigger_chart = alt.Chart(alt.Data(values=[
                {"trigger": t, "count": c}
                for t, c in zip(_trigger_counts["trigger"].to_list(), _trigger_counts["count"].to_list())
            ])).mark_bar().encode(
                x=alt.X("trigger:N", title="Trigger", sort="-y"),
                y=alt.Y("count:Q", title="Count"),
                color=alt.Color("trigger:N", legend=None),
                tooltip=[alt.Tooltip("trigger:N", title="Trigger"), alt.Tooltip("count:Q", title="Count")],
            ).properties(
                title="Events by Trigger",
                width="container",
                height=250,
            )
        else:
            trigger_chart = None
    else:
        trigger_chart = None
    return (trigger_chart,)


@app.cell
def _(filtered_df, alt, pl):
    # Bar chart: Individuals by Country
    if filtered_df.height > 0:
        _country_individuals = filtered_df.group_by("country").agg(
            pl.col("total_individuals").sum()
        ).sort("total_individuals", descending=True)

        country_chart = alt.Chart(alt.Data(values=[
            {"country": c, "individuals": i}
            for c, i in zip(_country_individuals["country"].to_list(), _country_individuals["total_individuals"].to_list())
        ])).mark_bar().encode(
            x=alt.X("country:N", title="Country", sort="-y"),
            y=alt.Y("individuals:Q", title="Individuals"),
            color=alt.Color("country:N", legend=None),
            tooltip=[alt.Tooltip("country:N", title="Country"), alt.Tooltip("individuals:Q", title="Individuals", format=",")],
        ).properties(
            title="Individuals Affected by Country",
            width="container",
            height=250,
        )
    else:
        country_chart = None
    return (country_chart,)


@app.cell
def _(filtered_df, alt, pl):
    # Bar chart: Movements by Country
    if filtered_df.height > 0:
        _country_movements = filtered_df.group_by("country").agg(
            pl.col("movement_count").sum()
        ).sort("movement_count", descending=True)

        movements_chart = alt.Chart(alt.Data(values=[
            {"country": c, "movements": m}
            for c, m in zip(_country_movements["country"].to_list(), _country_movements["movement_count"].to_list())
        ])).mark_bar().encode(
            x=alt.X("country:N", title="Country", sort="-y"),
            y=alt.Y("movements:Q", title="Movements"),
            color=alt.Color("country:N", legend=None),
            tooltip=[alt.Tooltip("country:N", title="Country"), alt.Tooltip("movements:Q", title="Movements")],
        ).properties(
            title="Movements by Country",
            width="container",
            height=250,
        )
    else:
        movements_chart = None
    return (movements_chart,)


@app.cell
def _(filtered_df, alt, pl):
    # Bar chart: Priority Needs (top priorities across all events)
    if filtered_df.height > 0:
        # Collect all priority needs
        _needs = []
        for _r in filtered_df.iter_rows(named=True):
            if _r["priority_need_1"]:
                _needs.append(_r["priority_need_1"])
            if _r["priority_need_2"]:
                _needs.append(_r["priority_need_2"])
            if _r["priority_need_3"]:
                _needs.append(_r["priority_need_3"])

        if _needs:
            _needs_df = pl.DataFrame({"need": _needs})
            _needs_counts = _needs_df.group_by("need").len().rename({"len": "count"}).sort("count", descending=True)

            needs_chart = alt.Chart(alt.Data(values=[
                {"need": n, "count": c}
                for n, c in zip(_needs_counts["need"].to_list(), _needs_counts["count"].to_list())
            ])).mark_bar().encode(
                x=alt.X("need:N", title="Priority Need", sort="-y"),
                y=alt.Y("count:Q", title="Count"),
                color=alt.Color("need:N", legend=None),
                tooltip=[alt.Tooltip("need:N", title="Priority Need"), alt.Tooltip("count:Q", title="Count")],
            ).properties(
                title="Priority Needs Distribution",
                width="container",
                height=250,
            )
        else:
            needs_chart = None
    else:
        needs_chart = None
    return (needs_chart,)


@app.cell
def _(filtered_df, alt, pl):
    # Bubble chart: Country overview (events vs individuals, bubble size = movements)
    if filtered_df.height > 0:
        _country_stats = filtered_df.group_by("country").agg([
            pl.len().alias("events"),
            pl.col("total_individuals").sum().alias("individuals"),
            pl.col("movement_count").sum().alias("movements"),
        ])

        bubble_chart = alt.Chart(alt.Data(values=[
            {
                "country": _s["country"],
                "events": _s["events"],
                "individuals": _s["individuals"],
                "movements": _s["movements"],
            }
            for _s in _country_stats.iter_rows(named=True)
        ])).mark_circle().encode(
            x=alt.X("events:Q", title="Number of Events"),
            y=alt.Y("individuals:Q", title="Individuals Affected"),
            size=alt.Size("movements:Q", title="Movements", scale=alt.Scale(range=[100, 2000])),
            color=alt.Color("country:N", title="Country"),
            tooltip=[
                alt.Tooltip("country:N", title="Country"),
                alt.Tooltip("events:Q", title="Events"),
                alt.Tooltip("individuals:Q", title="Individuals", format=","),
                alt.Tooltip("movements:Q", title="Movements"),
            ],
        ).properties(
            title="Country Overview: Events vs Individuals (bubble size = movements)",
            width="container",
            height=350,
        )
    else:
        bubble_chart = None
    return (bubble_chart,)


@app.cell
def _(type_chart, trigger_chart, country_chart, movements_chart, needs_chart, bubble_chart, mo):
    # Display charts in a grid
    if type_chart and trigger_chart:
        charts_display = mo.vstack([
            mo.md("### Analytics"),
            mo.hstack([
                mo.as_html(type_chart),
                mo.as_html(trigger_chart),
            ], justify="space-around", gap=2),
            mo.hstack([
                mo.as_html(country_chart) if country_chart else mo.md(""),
                mo.as_html(movements_chart) if movements_chart else mo.md(""),
            ], justify="space-around", gap=2),
            mo.as_html(needs_chart) if needs_chart else mo.md(""),
            mo.md("### Country Overview"),
            mo.as_html(bubble_chart) if bubble_chart else mo.md(""),
        ])
    else:
        charts_display = mo.md("")
    charts_display
    return


@app.cell
def _(filtered_df, alt, mo, pl):
    # Timeline chart
    if filtered_df.height > 0:
        _timeline_df = filtered_df.with_columns(
            pl.col("event_start").alias("date")
        ).group_by("date").agg([
            pl.len().alias("events"),
            pl.col("total_individuals").sum().alias("individuals"),
        ]).sort("date")

        timeline_chart = alt.Chart(alt.Data(values=[
            {"date": str(d), "events": e, "individuals": i}
            for d, e, i in zip(
                _timeline_df["date"].to_list(),
                _timeline_df["events"].to_list(),
                _timeline_df["individuals"].to_list()
            )
        ])).mark_line(point=True).encode(
            x=alt.X("date:T", title="Event Start Date"),
            y=alt.Y("individuals:Q", title="Individuals Affected"),
            tooltip=[
                alt.Tooltip("date:T", title="Date", format="%Y-%m-%d"),
                alt.Tooltip("events:Q", title="Events"),
                alt.Tooltip("individuals:Q", title="Individuals", format=","),
            ],
        ).properties(
            title="Individuals Affected Over Time",
            width="container",
            height=200,
        )

        timeline_display = mo.vstack([
            mo.md("### Timeline"),
            mo.as_html(timeline_chart),
        ])
    else:
        timeline_display = mo.md("")
    timeline_display
    return


@app.cell
def _(filtered_df, mo, pl, json):
    # Events table
    if filtered_df.height > 0:
        _table_df = filtered_df.select([
            "id", "country", "event_type", "triggers",
            "event_start", "event_end", "total_individuals", "movement_count"
        ]).with_columns([
            (pl.col("id").str.slice(0, 8) + "...").alias("id"),
            pl.col("event_start").cast(pl.Utf8),
            pl.col("event_end").cast(pl.Utf8),
        ])

        def format_triggers(triggers_json):
            if not triggers_json:
                return ""
            try:
                triggers_list = json.loads(triggers_json)
                return ", ".join(triggers_list)
            except (json.JSONDecodeError, TypeError):
                return str(triggers_json)

        _table_data = [
            {
                "ID": _row["id"],
                "Country": _row["country"],
                "Type": _row["event_type"],
                "Triggers": format_triggers(_row["triggers"]),
                "Start": _row["event_start"],
                "End": _row["event_end"],
                "Individuals": _row["total_individuals"],
                "Movements": _row["movement_count"],
            }
            for _row in _table_df.iter_rows(named=True)
        ]

        table_display = mo.vstack([
            mo.md("### Event Details"),
            mo.ui.table(_table_data),
        ])
    else:
        table_display = mo.md("")
    table_display
    return


if __name__ == "__main__":
    app.run()
