import sys
import os

sys.path.append(os.path.dirname(__file__))

import dash
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc

from components.sidebar import sidebar

from pages import (
    overview,
    customer_segmentation,
    market_basket,
    stock_recommendation,
    delivery_risk,
    product_search
)

app = dash.Dash(
    __name__,\
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True
)

server = app.server 

# =========================================================
# REGISTER ALL CALLBACKS (INI KUNCI UTAMA DASH MULTI PAGE)
# =========================================================
def register_all_callbacks(app):

    # Overview page
    if hasattr(overview, "register_callbacks"):
        overview.register_callbacks(app)

    # Product search page
    if hasattr(product_search, "register_callbacks"):
        product_search.register_callbacks(app)

    # Customer segmentation page
    if hasattr(customer_segmentation, "register_callbacks"):
        customer_segmentation.register_callbacks(app)

    # Market basket page
    if hasattr(market_basket, "register_callbacks"):
        market_basket.register_callbacks(app)

    # REVISI DISINI: Mendaftarkan Callback untuk Stock Recommendation
    if hasattr(stock_recommendation, "register_callbacks"):
        stock_recommendation.register_callbacks(app)

    # Delivery risk page
    if hasattr(delivery_risk, "register_callbacks"):
        delivery_risk.register_callbacks(app)


# Daftarkan semua callback ke objek app utama
register_all_callbacks(app)


# =========================
# LAYOUT UTAMA
# =========================
app.layout = html.Div([

    dcc.Location(id="url", refresh=False),

    sidebar,

    html.Div(
        id="page-content",
        style={
            "marginLeft": "260px",
            "width": "calc(100% - 260px)",
            "padding": "20px 24px",
            "boxSizing": "border-box",
            "minHeight": "100vh",
            "backgroundColor": "#ffffff"
        }
    )

])


# =========================
# ROUTING SYSTEM
# =========================
@app.callback(
    Output("page-content", "children"),
    Input("url", "pathname")
)
def render_page(pathname):

    if pathname in ["/", "/overview"]:
        return overview.layout

    elif pathname == "/customer":
        return customer_segmentation.layout

    elif pathname == "/basket":
        return market_basket.layout

    elif pathname == "/stock":
        return stock_recommendation.layout

    elif pathname == "/risk":
        return delivery_risk.layout

    elif pathname == "/search":
        return product_search.layout

    return html.Div(
        [
            html.H3("404 - Page Not Found"),
            html.P(f"Halaman dengan path {pathname} tidak ditemukan.")
        ],
        className="p-5 text-center text-danger"
    )


# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(debug=True)