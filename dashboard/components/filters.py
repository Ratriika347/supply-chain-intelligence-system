import dash_bootstrap_components as dbc
from dash import dcc, html

def global_filter(df):
    return html.Div([

        dbc.Row([

            dbc.Col([
                html.Label("Segment"),
                dcc.Dropdown(
                    id="filter-segment",
                    options=[{"label": i, "value": i} for i in df["Customer Segment"].dropna().unique()],
                    multi=True,
                    placeholder="All Segment"
                )
            ], md=4),

            dbc.Col([
                html.Label("Year"),
                dcc.Dropdown(
                    id="filter-year",
                    options=[{"label": int(i), "value": int(i)} for i in sorted(df["Year"].dropna().unique())],
                    multi=True,
                    placeholder="All Year"
                )
            ], md=4),

            dbc.Col([
                html.Label("Market"),
                dcc.Dropdown(
                    id="filter-market",
                    options=[{"label": i, "value": i} for i in df["Market"].dropna().unique()],
                    multi=True,
                    placeholder="All Market"
                )
            ], md=4),

        ], className="g-2")

    ], className="mb-3")