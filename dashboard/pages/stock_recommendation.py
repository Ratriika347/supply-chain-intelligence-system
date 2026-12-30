import os
import pandas as pd
import numpy as np
from dash import html, dcc, Input, Output, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# =========================================================
# LOAD DATA DARI HASIL NOTEBOOK
# =========================================================
DATA_PATH = "../data/result/fuzzy_inventory_recommendation.csv"

if os.path.exists(DATA_PATH):
    df_fuzzy = pd.read_csv(DATA_PATH)
else:
    df_fuzzy = pd.DataFrame({
        'Category_Name': ['Sporting Goods', 'Electronics', 'Accessories', 'Water Sports'],
        'Demand': [357, 9436, 5349, 15540],
        'Avg_Profit': [35.06, 12.95, 9.35, 20.92],
        'Stock_Recommendation': [50.0, 72.7, 50.0, 81.8],
        'Recommendation_Level': ['Medium Stock', 'High Stock', 'Medium Stock', 'High Stock']
    })

# Nilai statis dasar dari sebaran data untuk basis membership function
demand_min, demand_max = float(df_fuzzy['Demand'].min()), float(df_fuzzy['Demand'].max())
profit_min, profit_max = float(df_fuzzy['Avg_Profit'].min()), float(df_fuzzy['Avg_Profit'].max())
d_q1, d_q2 = df_fuzzy['Demand'].quantile([0.25, 0.75])
p_q1, p_q2 = df_fuzzy['Avg_Profit'].quantile([0.25, 0.75])

# Membuat list komponen Top 5 Kategori Teratas untuk direstock secara dinamis dari dataset
df_top5 = df_fuzzy.sort_values('Stock_Recommendation', ascending=False).head(5)
top5_list_items = [
    html.Li([
        html.Span(f"{i+1}. {row['Category_Name']}", className="fw-semibold text-dark"),
        dbc.Badge(f"Score: {row['Stock_Recommendation']:.1f}", color="success", className="ms-auto rounded-pill")
    ], className="list-group-item d-flex align-items-center justify-content-between py-2 small")
    for i, row in df_top5.iterrows()
]

# =========================================================
# INFERENCE ENGINE LOGIKA FUZZY
# =========================================================
def run_fuzzy_simulation(input_demand, input_profit):
    demand = ctrl.Antecedent(np.arange(demand_min, demand_max + 1, 1), 'demand')
    profit = ctrl.Antecedent(np.arange(profit_min, profit_max + 1, 0.1), 'profit')
    stock = ctrl.Consequent(np.arange(0, 101, 1), 'stock')

    demand['low'] = fuzz.trimf(demand.universe, [demand_min, demand_min, d_q1])
    demand['medium'] = fuzz.trimf(demand.universe, [d_q1, (d_q1 + d_q2)/2, d_q2])
    demand['high'] = fuzz.trimf(demand.universe, [d_q2, demand_max, demand_max])

    profit['low'] = fuzz.trimf(profit.universe, [profit_min, profit_min, p_q1])
    profit['medium'] = fuzz.trimf(profit.universe, [p_q1, (p_q1 + p_q2)/2, p_q2])
    profit['high'] = fuzz.trimf(profit.universe, [p_q2, profit_max, profit_max])

    stock['low'] = fuzz.trimf(stock.universe, [0, 0, 40])
    stock['medium'] = fuzz.trimf(stock.universe, [20, 50, 80])
    stock['high'] = fuzz.trimf(stock.universe, [60, 100, 100])

    rules = [
        ctrl.Rule(demand['high'] & profit['high'], stock['high']),
        ctrl.Rule(demand['high'] & profit['medium'], stock['high']),
        ctrl.Rule(demand['high'] & profit['low'], stock['medium']),
        ctrl.Rule(demand['medium'] & profit['high'], stock['high']),
        ctrl.Rule(demand['medium'] & profit['medium'], stock['medium']),
        ctrl.Rule(demand['medium'] & profit['low'], stock['low']),
        ctrl.Rule(demand['low'] & profit['high'], stock['medium']),
        ctrl.Rule(demand['low'] & profit['medium'], stock['low']),
        ctrl.Rule(demand['low'] & profit['low'], stock['low'])
    ]

    stock_ctrl = ctrl.ControlSystem(rules)
    stock_sim = ctrl.ControlSystemSimulation(stock_ctrl)
    stock_sim.input['demand'] = input_demand
    stock_sim.input['profit'] = input_profit
    stock_sim.compute()
    return stock_sim.output['stock']

# =========================================================
# LAYOUT HALAMAN (HORIZONTAL SPLIT)
# =========================================================
layout = html.Div([
    
    html.Div([
        html.H2("Stock Recommendation", style={"fontWeight": "700", "color": "#111827"}),
        html.P("Fuzzy Logic Inventory System berdasarkan Demand dan Average Profit.", style={"color": "#6B7280", "marginBottom": "0px"})
    ]),

    html.Br(),
    
    # AREA ATAS: DROPDOWN & VISUALISASI GRAFIK
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.Label("Pilih Kategori Barang Pre-load:", className="fw-bold text-secondary mb-2"),
                    dcc.Dropdown(
                        id='dropdown-category',
                        options=[{'label': cat, 'value': cat} for cat in df_fuzzy['Category_Name'].unique()],
                        placeholder="Pilih kategori untuk menampilkan visualisasi keanggotaan...",
                        className="mb-3"
                    ),
                    dcc.Graph(id='graph-fuzzy-membership', config={'displayModeBar': False})
                ])
            ], className="shadow-sm mb-4")
        ], width=12)
    ]),

    # AREA BAWAH (SPLIT KOLOM): SLIDERS KIRI & TABEL KANAN
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Live Parameters & Simulation", className="mb-0 text-blue")),
                dbc.CardBody([
                    html.Div([
                        html.Label("Demand Value (Total Order Qty):", className="fw-bold text-secondary mb-1 small"),
                        dcc.Slider(
                            id='slider-demand',
                            min=int(demand_min),
                            max=int(demand_max),
                            step=1,
                            value=int((demand_min + demand_max)/2),
                            marks={int(demand_min): str(int(demand_min)), int(demand_max): str(int(demand_max))},
                            tooltip={"placement": "bottom", "always_visible": True}
                        ),
                    ], className="mb-4"),
                    
                    html.Div([
                        html.Label("Average Profit Value ($):", className="fw-bold text-secondary mb-1 small"),
                        dcc.Slider(
                            id='slider-profit',
                            min=float(profit_min),
                            max=float(profit_max),
                            step=0.1,
                            value=float((profit_min + profit_max)/2),
                            marks={int(profit_min): str(int(profit_min)), int(profit_max): str(int(profit_max))},
                            tooltip={"placement": "bottom", "always_visible": True}
                        ),
                    ], className="mb-4"),

                    # Tampilan Output Skor Hasil Simulasi
                    html.Div(id='fuzzy-result-box', className="p-3 bg-light border rounded text-center mb-4"),
                    
                    # TOP 5 BARANG HARUS DIRESTOCK
                    html.Div([
                        html.Label("Top 5 Categories to Restock:", className="fw-bold text-danger mb-2 small d-flex align-items-center"),
                        html.Ul(top5_list_items, className="list-group list-group-flush border rounded shadow-xs")
                    ])
                ])
            ], className="shadow-sm mb-4")
        ], lg=5, md=12),

        # Kolom Kanan Bawah: Tabel Data Hasil Analisis
        dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Hasil Rekomendasi Stok per Kategori", className="mb-0 text-blue")),
                    dbc.CardBody([
                        dash_table.DataTable(
                            id='table-fuzzy-recommendations',
                            columns=[
                                {"name": "Kategori Nama", "id": "Category_Name"},
                                {"name": "Demand", "id": "Demand", "type": "numeric"},
                                {"name": "Avg Profit", "id": "Avg_Profit", "type": "numeric"},
                                {"name": "Fuzzy Score", "id": "Stock_Recommendation", "type": "numeric"},
                                {"name": "Status", "id": "Recommendation_Level"}
                            ],
                            data=df_fuzzy.sort_values('Stock_Recommendation', ascending=False).to_dict('records'),
                            page_size=10,
                            filter_action="native",
                            style_header={'backgroundColor': '#f8f9fa', 'fontWeight': 'bold', 'color': '#495057'},
                            style_cell={'textAlign': 'left', 'padding': '10px', 'fontFamily': 'Segoe UI, sans-serif', 'fontSize': '13px'},
                            style_data_conditional=[
                                {'if': {'column_id': 'Recommendation_Level', 'filter_query': '{Recommendation_Level} = "High Stock"'}, 'backgroundColor': '#d4edda', 'color': '#155724', 'fontWeight': 'bold'},
                                {'if': {'column_id': 'Recommendation_Level', 'filter_query': '{Recommendation_Level} = "Medium Stock"'}, 'backgroundColor': '#fff3cd', 'color': '#856404'},
                                {'if': {'column_id': 'Recommendation_Level', 'filter_query': '{Recommendation_Level} = "Low Stock"'}, 'backgroundColor': '#f8d7da', 'color': '#721c24'}
                            ]
                        )
                    ])
                ], className="shadow-sm")
        ], lg=7, md=12)
    ])
], style={
    "padding": "25px",
    "backgroundColor": "#FAFAFB",
    "minHeight": "100vh"})


# =========================================================
# CALLBACKS MANAGEMENT
# =========================================================
def register_callbacks(app):
    
    @app.callback(
        [Output('slider-demand', 'value'),
         Output('slider-profit', 'value')],
        Input('dropdown-category', 'value'),
        prevent_initial_call=True
    )
    def update_sliders_from_dropdown(selected_category):
        if not selected_category:
            return int((demand_min + demand_max)/2), float((profit_min + profit_max)/2)
        
        row = df_fuzzy[df_fuzzy['Category_Name'] == selected_category].iloc[0]
        return int(row['Demand']), float(row['Avg_Profit'])

    @app.callback(
        [Output('fuzzy-result-box', 'children'),
         Output('graph-fuzzy-membership', 'figure')],
        [Input('slider-demand', 'value'),
         Input('slider-profit', 'value')]
    )
    def update_dashboard_outputs(input_demand, input_profit):
        try:
            score = run_fuzzy_simulation(input_demand, input_profit)
            if score <= 40:
                level, badge_color = "Low Stock", "danger"
            elif score <= 70:
                level, badge_color = "Medium Stock", "warning"
            else:
                level, badge_color = "High Stock", "success"
                
            result_html = html.Div([
                html.H6("Hasil Kalkulasi Real-time:", className="text-muted mb-1 small"),
                html.H3(f"{score:.2f} Pts", className=f"text-{badge_color} fw-bold mb-1"),
                dbc.Badge(level, color=badge_color, className="px-3 py-1 fs-6 rounded-pill")
            ])
        except Exception as e:
            score = 50.0
            result_html = html.Div([html.Span("Input di luar semesta koordinat fuzzy.", className="text-danger")])

        x_stock = np.arange(0, 101, 1)
        stock_low = fuzz.trimf(x_stock, [0, 0, 40])
        stock_med = fuzz.trimf(x_stock, [20, 50, 80])
        stock_high = fuzz.trimf(x_stock, [60, 100, 100])

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x_stock, y=stock_low, name='Low Stock', line=dict(color='#dc3545', width=2), fill='tozeroy', opacity=0.1))
        fig.add_trace(go.Scatter(x=x_stock, y=stock_med, name='Medium Stock', line=dict(color='#ffc107', width=2), fill='tozeroy', opacity=0.1))
        fig.add_trace(go.Scatter(x=x_stock, y=stock_high, name='High Stock', line=dict(color='#28a745', width=2), fill='tozeroy', opacity=0.1))

        fig.add_vline(x=score, line_width=3, line_dash="dash", line_color="purple", 
                      annotation_text=f"Current Score: {score:.1f}", annotation_position="top right")

        fig.update_layout(
            title=f"Fuzzy Output Membership Function (Current Position Analysis)",
            xaxis_title="Stock Recommendation Scale Value (0 - 100)",
            yaxis_title="Membership Degree (μ)",
            height=260,
            margin=dict(l=40, r=40, t=45, b=40),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            template="plotly_white"
        )

        return result_html, fig