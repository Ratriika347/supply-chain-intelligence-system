import pandas as pd
from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.express as px

# =========================
# LOAD DATA
# =========================
rfm = pd.read_csv("../data/result/customer_segmentation.csv")
rfm.columns = rfm.columns.str.strip()

# =========================
# CHECK COLUMN SAFETY
# =========================
required_cols = [
    "Customer_ID",
    "Recency",
    "Frequency",
    "Monetary",
    "Customer_Segment"
]

missing = [col for col in required_cols if col not in rfm.columns]
if missing:
    raise ValueError(f"Missing columns in dataset: {missing}")

# =========================
# DONUT CHART (SEGMENT DISTRIBUTION)
# =========================
segment_count = rfm["Customer_Segment"].value_counts().reset_index()
segment_count.columns = ["Customer_Segment", "Count"]

donut_fig = px.pie(
    segment_count,
    names="Customer_Segment",
    values="Count",
    hole=0.6,
    color_discrete_sequence=px.colors.qualitative.Set2
)

donut_fig.update_layout(
    height=360,
    paper_bgcolor="white",
    margin=dict(l=20, r=20, t=20, b=20)
)

# =========================
# BAR CHART (RFM AVG PER SEGMENT) - FACET COLUMN FIX
# =========================
segment_rfm = rfm.groupby("Customer_Segment")[["Recency", "Frequency", "Monetary"]].mean().reset_index()

segment_melted = segment_rfm.melt(
    id_vars="Customer_Segment", 
    value_vars=["Recency", "Frequency", "Monetary"],
    var_name="Metric",
    value_name="Value"
)

rfm_fig = px.bar(
    segment_melted,
    x="Customer_Segment",
    y="Value",
    color="Metric",
    facet_col="Metric",
    title="Average RFM per Segment",
    color_discrete_sequence=["#3B82F6", "#10B981", "#F59E0B"]
)

rfm_fig.update_yaxes(matches=None, showticklabels=True)

rfm_fig.update_layout(
    height=360,
    paper_bgcolor="white",
    plot_bgcolor="white",
    margin=dict(l=20, r=20, t=60, b=20),
    showlegend=False 
)

# =========================
# TOP CUSTOMER TABLE
# =========================
top_customers = rfm.sort_values("Monetary", ascending=False).head(10).copy()
top_customers["Monetary"] = top_customers["Monetary"].apply(lambda x: f"${x:,.2f}")

# =========================
# CARD COMPONENT
# =========================
def card(title, content):
    return dbc.Card(
        dbc.CardBody([
            html.H5(title, style={
                "fontWeight": "600",
                "marginBottom": "12px",
                "color": "#111827"
            }),
            content
        ]),
        style={
            "border": "1px solid #E5E7EB",
            "borderRadius": "14px",
            "boxShadow": "0 2px 6px rgba(0,0,0,0.05)",
            "backgroundColor": "white",
            "height": "100%" 
        }
    )

# =========================
# LAYOUT
# =========================
layout = html.Div([
    html.Div([
        html.H2("Customer Segmentation", style={"fontWeight": "700", "color": "#111827"}),
        html.P("Temukan clustering customer menggunakan algoritma K-Means Clustering.", style={"color": "#6B7280", "marginBottom": "0px"})
    ]),

    html.Br(),

    # ROW 1
    dbc.Row([
        dbc.Col(
            card("Segment Distribution", dcc.Graph(figure=donut_fig)),
            md=4 
        ),
        dbc.Col(
            card("RFM Behavior per Segment", dcc.Graph(figure=rfm_fig)),
            md=8
        ),
    ], className="g-3 mb-4"),

    # ROW 2
    dbc.Row([
        dbc.Col(
            card(
                "Top 10 High-Value Customers",
                dbc.Table.from_dataframe(
                    top_customers[
                        ["Customer_ID", "Customer_Segment", "Recency", "Frequency", "Monetary"]
                    ], 
                    striped=True,
                    bordered=True,
                    hover=True,
                    size="sm",
                    style={"fontSize": "13px"}
                )
            ),
            md=8
        ),
        dbc.Col(
            card(
                "Segmentation Insight",
                html.Div([
                    html.Div([
                        html.Span("• High Value", style={"fontWeight": "bold", "color": "#3B82F6"}),
                        html.Span(" = Pembelian belum lama (Recency rendah), sering belanja, & nominal besar")
                    ], className="mb-3"),
                    html.Div([
                        html.Span("• Mid Value", style={"fontWeight": "bold", "color": "#10B981"}),
                        html.Span(" = Recency, frekuensi, & nominal belanja berada di tingkat menengah")
                    ], className="mb-3"),
                    html.Div([
                        html.Span("• Low Value", style={"fontWeight": "bold", "color": "#EF4444"}),
                        html.Span(" = Sudah lama tidak transaksi (Recency tinggi), jarang belanja, & nominal kecil")
                    ])
                ], style={"fontSize": "14px", "color": "#4B5563"})
            ),
            md=4
        )
    ], className="g-3")

], style={
    "padding": "25px",
    "backgroundColor": "#FAFAFB",
    "minHeight": "100vh"
})