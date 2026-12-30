import pandas as pd
import joblib
import numpy as np

from dash import html, Input, Output, State
import dash_bootstrap_components as dbc
from sklearn.metrics.pairwise import cosine_similarity

# ==========================================
# LOAD MODEL & DATA
# ==========================================
tfidf = joblib.load("../models/tfidf_vectorizer.pkl")
tfidf_matrix = joblib.load("../models/tfidf_matrix.pkl")
df_products = joblib.load("../models/products.pkl")

df_products = pd.DataFrame(df_products)
df_products.columns = df_products.columns.str.strip()

cosine_sim_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)

# ==========================================
# SIMULATED BUSINESS INTELLIGENCE LAYER
# ==========================================
np.random.seed(42)

df_products["popularity"] = np.random.rand(len(df_products))
df_products["margin"] = np.random.rand(len(df_products))
df_products["stock_pressure"] = np.random.rand(len(df_products))
df_products["demand_score"] = np.random.rand(len(df_products))

# ==========================================
# DECISION INTELLIGENCE ENGINE
# ==========================================
def compute_decision_score(row, similarity):
    return (
        0.40 * similarity +
        0.20 * row["popularity"] +
        0.20 * row["margin"] +
        0.20 * row["stock_pressure"]
    )

def classify_action(score, row):
    if row["stock_pressure"] > 0.8 and row["demand_score"] > 0.6:
        return "RESTOCK NOW"
    elif score > 0.75:
        return "PROMOTE"
    elif score > 0.55:
        return "PRIORITIZE"
    elif row["margin"] < 0.3:
        return "LOW MARGIN"
    else:
        return "NORMAL"

# ==========================================
# SEARCH ENGINE
# ==========================================
def search_product(query, top_k=5):
    if not query or str(query).strip() == "":
        return pd.DataFrame()

    query_vec = tfidf.transform([query.lower()])
    similarity = cosine_similarity(query_vec, tfidf_matrix).flatten()

    top_idx = similarity.argsort()[-top_k:][::-1]

    result = df_products.iloc[top_idx].copy()
    result["similarity"] = similarity[top_idx]

    result["decision_score"] = result.apply(
        lambda row: compute_decision_score(row, row["similarity"]),
        axis=1
    )

    result["action"] = result.apply(
        lambda row: classify_action(row["decision_score"], row),
        axis=1
    )

    return result

def get_similar_products(product_name, top_k=5):
    matches = df_products[
        df_products["Product Name"].str.lower() == product_name.lower()
    ]

    if len(matches) == 0:
        return pd.DataFrame()

    idx = matches.index[0]
    similarity_scores = cosine_sim_matrix[idx]

    similar_indices = similarity_scores.argsort()[::-1][1:top_k+1]

    rec = df_products.iloc[similar_indices].copy()
    rec["similarity"] = similarity_scores[similar_indices]

    rec["decision_score"] = rec.apply(
        lambda row: compute_decision_score(row, row["similarity"]),
        axis=1
    )

    rec["action"] = rec.apply(
        lambda row: classify_action(row["decision_score"], row),
        axis=1
    )

    return rec

# ==========================================
# EMPTY STATE
# ==========================================
def render_empty_state():
    return html.Div([
        html.Div([
            html.I(className="bi bi-search", style={
                "fontSize": "52px",
                "color": "#9CA3AF"
            }),
            html.H3("Product Intelligence Search", style={
                "marginTop": "10px",
                "fontWeight": "700"
            }),
            html.P(
                "Search products to get data-driven business decisions (Promote, Restock, Prioritize)",
                style={"color": "#6B7280"}
            )
        ], className="text-center py-5"),

        html.Div([
            html.Span("Try: ", style={"fontWeight": "600"}),
            html.Div([
                dbc.Badge("shoes", color="light", text_color="dark", className="me-2"),
                dbc.Badge("laptop", color="light", text_color="dark", className="me-2"),
                dbc.Badge("watch", color="light", text_color="dark", className="me-2"),
                dbc.Badge("headphones", color="light", text_color="dark")
            ])
        ], className="text-center")
    ], style={
        "padding": "60px",
        "border": "2px dashed #E5E7EB",
        "borderRadius": "14px",
        "backgroundColor": "#FAFAFA"
    })

# ==========================================
# UI COMPONENTS
# ==========================================
def render_search_row(idx, row):
    return html.Div([
        dbc.Row([
            dbc.Col(html.Span(f"{idx+1}", style={
                "fontWeight": "bold",
                "color": "#4F46E5"
            }), width=1),

            dbc.Col([
                html.Div(row["Product Name"], style={
                    "fontWeight": "600"
                }),
                html.Small(row.get("Category Name", ""), style={
                    "color": "#6B7280"
                }),
                html.Div(row["action"], style={
                    "marginTop": "4px",
                    "fontSize": "10px",
                    "fontWeight": "700",
                    "color": "#4B5563",
                    "backgroundColor": "#F3F4F6",
                    "display": "inline-block",
                    "padding": "2px 6px",
                    "borderRadius": "4px"
                })
            ], width=8),

            dbc.Col([
                html.Div(f"{row['decision_score']:.3f}", style={
                    "fontWeight": "700",
                    "color": "#4F46E5"
                }),
                html.Small("decision score", style={
                    "color": "#9CA3AF",
                    "fontSize": "11px"
                })
            ], width=3, className="text-end")

        ], className="align-items-center py-2",
           style={"borderBottom": "1px solid #F3F4F6"})
    ])

def render_decision_panel(results):
    best_action = results.iloc[0]["action"]
    avg_score = results["decision_score"].mean()

    return dbc.Card([
        dbc.CardBody([
            html.H5("Decision Intelligence Layer", style={
                "fontWeight": "700",
                "display": "flex",
                "alignItems": "center",
                "gap": "8px"
            }),
            html.Div([
                html.Strong("Recommended Action: "),
                html.Span(best_action, style={
                    "color": "#4F46E5",
                    "fontWeight": "600"
                })
            ]),
            html.Div([
                html.Strong("System Score: "),
                html.Span(f"{avg_score:.2f}")
            ], className="mt-2"),
            html.Div(
                "Model combines semantic similarity with business signals (margin, stock pressure, demand index).",
                style={"color": "#6B7280", "fontSize": "12px", "marginTop": "8px"}
            )
        ])
    ], style={
        "backgroundColor": "#F9FAFB",
        "border": "1px solid #E5E7EB",
        "borderRadius": "12px"
    })

def render_recommendation_card(row):
    return dbc.Col([
        dbc.Card([
            dbc.CardBody([
                html.Div([
                    html.I(className="bi bi-image", style={"fontSize": "20px", "color": "#9CA3AF"})
                ], style={
                    "backgroundColor": "#F3F4F6",
                    "borderRadius": "8px",
                    "height": "80px",
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "center",
                    "marginBottom": "12px"
                }),

                html.Div(row["Product Name"], style={
                    "fontWeight": "600",
                    "fontSize": "12px",
                    "lineHeight": "1.3",
                    "height": "32px",
                    "overflow": "hidden",
                    "marginBottom": "4px"
                }),

                html.Small(row.get("Category Name", ""), style={
                    "color": "#6B7280",
                    "display": "block",
                    "fontSize": "11px",
                    "marginBottom": "8px"
                }),

                html.Div([
                    html.Div(f"{row['action']}", style={
                        "fontWeight": "700",
                        "fontSize": "10px",
                        "color": "#4B5563"
                    }),
                    html.Div(f"Score: {row['similarity']:.3f}", style={
                        "color": "#4F46E5",
                        "fontSize": "11px",
                        "fontWeight": "600"
                    })
                ], style={"borderTop": "1px solid #F3F4F6", "paddingTop": "8px"})

            ], className="text-center p-2")
        ], style={
            "borderRadius": "12px",
            "border": "1px solid #E5E7EB",
            "height": "100%",
            "boxShadow": "0 2px 4px rgba(0,0,0,0.02)"
        })
    ], md=2, style={"minWidth": "140px"})

# ==========================================
# LAYOUT
# ==========================================
layout = html.Div([
    html.Div([
        html.H2("Product Search", style={"fontWeight": "700", "color": "#111827"}),
        html.P("Temukan produk yang sesuai dengan kebutuhan Anda.", style={"color": "#6B7280", "marginBottom": "0px"})
    ]),

    html.Br(),

    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Input(
                        id="search-input",
                        placeholder="Search products..."
                    )
                ], md=10),

                dbc.Col([
                    dbc.Button(
                        "Search",
                        id="search-btn",
                        color="primary",
                        n_clicks=0,
                        style={"width": "100%"}
                    )
                ], md=2)
            ])
        ])
    ], className="mb-4"),

    html.Div(id="search-result")

], style={
    "padding": "25px",
    "backgroundColor": "#FAFAFB",
    "minHeight": "100vh"})

# ==========================================
# CALLBACK
# ==========================================
def register_callbacks(app):
    @app.callback(
        Output("search-result", "children"),
        Input("search-btn", "n_clicks"),
        State("search-input", "value"),
        prevent_initial_call=False
    )
    def update_search(n_clicks, query):
        if n_clicks == 0 and not query:
            return render_empty_state()

        if not query or str(query).strip() == "":
            return html.Div("Enter a product name", className="text-danger")

        results = search_product(query)

        if results.empty:
            return html.Div("No results found", className="text-muted")

        recommendations = get_similar_products(
            results.iloc[0]["Product Name"]
        )

        decision_panel = render_decision_panel(results)

        return html.Div([
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Top Results", style={"fontWeight": "600", "backgroundColor": "white"}),
                        dbc.CardBody([
                            render_search_row(i, row)
                            for i, (_, row) in enumerate(results.iterrows())
                        ])
                    ], style={"boxShadow": "0 2px 8px rgba(0,0,0,0.03)", "border": "1px solid #E5E7EB"})
                ], md=5),

                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Recommendations", style={"fontWeight": "600", "backgroundColor": "white"}),
                        dbc.CardBody([
                            dbc.Row([
                                render_recommendation_card(row)
                                for _, row in recommendations.iterrows()
                            ], className="flex-nowrap overflow-auto", style={"paddingBottom": "10px"})
                        ])
                    ], style={"boxShadow": "0 2px 8px rgba(0,0,0,0.03)", "border": "1px solid #E5E7EB"})
                ], md=7)
            ]),

            html.Div(decision_panel, className="mt-3")
        ])