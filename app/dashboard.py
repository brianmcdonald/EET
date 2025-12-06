"""
Emergency Event Tracking Dashboard - Marimo App

This interactive dashboard provides analytics and visualizations
for emergency displacement events.
"""

import marimo

__generated_with = "0.9.0"
app = marimo.App(width="full")


@app.cell
def __():
    import marimo as mo
    import requests
    import pandas as pd
    import plotly.express as px
    from datetime import datetime
    return mo, requests, pd, px, datetime


@app.cell
def __(mo):
    mo.md("""
    # Emergency Event Tracking Dashboard

    This dashboard provides real-time analytics and visualizations of emergency displacement events.
    """)
    return


@app.cell
def __(mo, requests):
    """Fetch events from API"""

    # API endpoint (adjust based on deployment)
    API_URL = "http://localhost:8000/api/events"

    try:
        response = requests.get(API_URL)
        if response.status_code == 200:
            events_data = response.json()
            mo.md(f"✅ **Loaded {len(events_data)} events**")
        else:
            events_data = []
            mo.md(f"⚠️ **Could not load events** (Status: {response.status_code})")
    except Exception as e:
        events_data = []
        mo.md(f"❌ **Error connecting to API:** {str(e)}")

    return events_data, API_URL


@app.cell
def __(mo, events_data, pd):
    """Convert to DataFrame"""

    if not events_data:
        df = pd.DataFrame()
        mo.md("No events to display")
    else:
        # Flatten the data for analysis
        df = pd.DataFrame(events_data)

        # Calculate total individuals displaced per event
        df['total_individuals'] = df['movements'].apply(
            lambda movs: sum(m['individuals'] for m in movs)
        )

        # Convert dates
        df['eventStart'] = pd.to_datetime(df['eventStart'])
        df['eventEnd'] = pd.to_datetime(df['eventEnd'])
        df['duration_days'] = (df['eventEnd'] - df['eventStart']).dt.days

        mo.md(f"""
        ## Overview

        - **Total Events:** {len(df)}
        - **Total Individuals Affected:** {df['total_individuals'].sum():,}
        - **Countries Affected:** {df['country'].nunique()}
        - **Date Range:** {df['eventStart'].min().strftime('%Y-%m-%d')} to {df['eventEnd'].max().strftime('%Y-%m-%d')}
        """)

    return df,


@app.cell
def __(mo, df, px):
    """Events by Country"""

    if not df.empty:
        country_stats = df.groupby('country').agg({
            'id': 'count',
            'total_individuals': 'sum'
        }).reset_index()
        country_stats.columns = ['Country', 'Event Count', 'Total Individuals']

        fig_country = px.bar(
            country_stats,
            x='Country',
            y='Total Individuals',
            title='Displacement by Country',
            labels={'Total Individuals': 'Number of Individuals'},
            color='Event Count',
            color_continuous_scale='Viridis'
        )

        mo.md("## Displacement by Country")
        mo.ui.plotly(fig_country)
    else:
        mo.md("_No data to visualize_")

    return country_stats, fig_country


@app.cell
def __(mo, df, px):
    """Events by Type"""

    if not df.empty:
        type_stats = df.groupby('eventType').agg({
            'id': 'count',
            'total_individuals': 'sum'
        }).reset_index()
        type_stats.columns = ['Event Type', 'Event Count', 'Total Individuals']

        fig_type = px.pie(
            type_stats,
            values='Total Individuals',
            names='Event Type',
            title='Displacement by Event Type',
            hole=0.4
        )

        mo.md("## Event Type Distribution")
        mo.ui.plotly(fig_type)
    else:
        mo.md("_No data to visualize_")

    return type_stats, fig_type


@app.cell
def __(mo, df, px):
    """Timeline of Events"""

    if not df.empty:
        # Create timeline data
        timeline_df = df[['eventStart', 'country', 'eventType', 'total_individuals']].copy()
        timeline_df['date'] = timeline_df['eventStart'].dt.to_period('M').astype(str)

        monthly_stats = timeline_df.groupby('date').agg({
            'total_individuals': 'sum',
            'country': 'count'
        }).reset_index()
        monthly_stats.columns = ['Month', 'Total Individuals', 'Event Count']

        fig_timeline = px.line(
            monthly_stats,
            x='Month',
            y='Total Individuals',
            title='Displacement Timeline',
            markers=True,
            labels={'Total Individuals': 'Number of Individuals'}
        )

        mo.md("## Displacement Timeline")
        mo.ui.plotly(fig_timeline)
    else:
        mo.md("_No data to visualize_")

    return timeline_df, monthly_stats, fig_timeline


@app.cell
def __(mo, df, px):
    """Trigger Analysis"""

    if not df.empty:
        trigger_stats = df.groupby('trigger').agg({
            'id': 'count',
            'total_individuals': 'sum'
        }).reset_index()
        trigger_stats.columns = ['Trigger', 'Event Count', 'Total Individuals']

        fig_trigger = px.bar(
            trigger_stats,
            x='Trigger',
            y=['Event Count', 'Total Individuals'],
            title='Events by Trigger Type',
            barmode='group'
        )

        mo.md("## Trigger Analysis")
        mo.ui.plotly(fig_trigger)
    else:
        mo.md("_No data to visualize_")

    return trigger_stats, fig_trigger


@app.cell
def __(mo, df):
    """Data Table"""

    if not df.empty:
        # Show detailed table
        display_df = df[['country', 'eventType', 'eventStart', 'eventEnd',
                         'trigger', 'total_individuals', 'duration_days']].copy()
        display_df.columns = ['Country', 'Event Type', 'Start Date', 'End Date',
                              'Trigger', 'Individuals', 'Duration (days)']

        mo.md("## Detailed Event Data")
        mo.ui.table(display_df)
    else:
        mo.md("_No events in database_")

    return display_df,


@app.cell
def __(mo):
    mo.md("""
    ---

    **Data Source:** Emergency Event Tracking API
    **Updated:** Real-time
    **Powered by:** Marimo + FastAPI
    """)
    return


if __name__ == "__main__":
    app.run()
