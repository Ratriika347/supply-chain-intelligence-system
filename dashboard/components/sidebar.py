from dash import html
import dash_bootstrap_components as dbc

sidebar = html.Div(
    [

        # =========================
        # BRAND (PRO VERSION)
        # =========================
        html.Div(
            [
                html.Div(
                    [
                        html.Img(
                            src="/assets/logo.png",
                            style={
                                "width": "38px",
                                "height": "38px",
                                "borderRadius": "10px",
                                "marginRight": "12px",
                                "boxShadow": "0 0 12px rgba(59,130,246,0.25)"
                            }
                        ),

                        html.Div(
                            [
                                html.Div(
                                    "SCIS",
                                    style={
                                        "fontSize": "22px",
                                        "fontWeight": "700",
                                        "color": "white",
                                        "lineHeight": "1"
                                    }
                                ),
                                html.Div(
                                    "Supply Chain Intelligence System",
                                    style={
                                        "fontSize": "11px",
                                        "color": "#94A3B8",
                                        "marginTop": "3px"
                                    }
                                )
                            ]
                        )
                    ],
                    style={
                        "display": "flex",
                        "alignItems": "center",
                        "padding": "14px",
                        "borderRadius": "14px",
                        "background": "rgba(255,255,255,0.03)",
                        "border": "1px solid rgba(255,255,255,0.06)"
                    }
                )
            ],
            style={"marginBottom": "18px"}
        ),

        html.Hr(style={"borderColor": "#1E293B"}),

        # =========================
        # MENU LABEL
        # =========================
        html.P(
            "MAIN MENU",
            style={
                "color": "#64748B",
                "fontSize": "11px",
                "letterSpacing": "1px",
                "marginTop": "10px"
            }
        ),

        # =========================
        # NAVIGATION (PRO ITEMS)
        # =========================
        html.Div(
            [

                dbc.NavLink([
                    html.I(className="bi bi-speedometer2 me-2"),
                    "Dashboard"
                ], href="/", active="exact", className="nav-item"),

                dbc.NavLink([
                    html.I(className="bi bi-people me-2"),
                    "Customer Segmentation"
                ], href="/customer", active="exact", className="nav-item"),

                dbc.NavLink([
                    html.I(className="bi bi-cart3 me-2"),
                    "Market Basket"
                ], href="/basket", active="exact", className="nav-item"),

                dbc.NavLink([
                    html.I(className="bi bi-box-seam me-2"),
                    "Stock Recommendation"
                ], href="/stock", active="exact", className="nav-item"),

                dbc.NavLink([
                    html.I(className="bi bi-exclamation-triangle me-2"),
                    "Late Delivery Risk"
                ], href="/risk", active="exact", className="nav-item"),

                dbc.NavLink([
                    html.I(className="bi bi-search me-2"),
                    "Product Search"
                ], href="/search", active="exact", className="nav-item"),

            ],
            className="sidebar-nav"
        ), 
        
        html.Div(
            html.Img(
                src="/assets/pict_sidebar.png",
                style={
                    "width": "100%",
                    "opacity": "0.9"
                }
            ),
            style={
                "position": "absolute",
                "bottom": "10px",
                "left": "0",
                "right": "0",
                "padding": "0 12px",
                "textAlign": "center"
            }
        )

    ],

    style={
        "position": "fixed",
        "top": 0,
        "left": 0,
        "bottom": 0,
        "width": "270px",
        "padding": "20px 14px",
        "background": "linear-gradient(180deg, #0B1220 0%, #012365 100%)",
        "borderRight": "1px solid rgba(255,255,255,0.05)",
        "boxShadow": "2px 0 18px rgba(0,0,0,0.45)",
        "overflowY": "auto"
    }
)