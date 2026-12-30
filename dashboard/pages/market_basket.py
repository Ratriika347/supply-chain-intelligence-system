import os
import pandas as pd
import numpy as np
from dash import html, dcc, Input, Output, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

# =========================================================
# LOAD DATA & CLEANING HASIL TRAIN APRIORI
# =========================================================
DATA_PATH = "../data/result/association_rules.csv"

def load_and_clean_rules():
    if os.path.exists(DATA_PATH):
        raw_df = pd.read_csv(DATA_PATH)
    else:
        raw_df = pd.DataFrame({
            'antecedents': ["frozenset({'Sugar'})", "frozenset({'Milk'})", "frozenset({'Bread'})"],
            'consequents': ["frozenset({'Coffee'})", "frozenset({'Cereal'})", "frozenset({'Butter'})"],
            'support': [0.054, 0.032, 0.045],
            'confidence': [0.65, 0.42, 0.55],
            'lift': [2.1, 1.8, 2.4]
        })
    
    rename_dict = {
        'antecedents': 'Antecedents',
        'consequents': 'Consequents',
        'support': 'Support',
        'confidence': 'Confidence',
        'lift': 'Lift'
    }
    df = raw_df.rename(columns=rename_dict).copy()
    
    for col in ['Antecedents', 'Consequents']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.replace("frozenset", "", regex=False)
            df[col] = df[col].astype(str).str.replace(r"[{}'\"]", "", regex=True)
            df[col] = df[col].str.strip()
            
    return df

# Inisialisasi Dataframe Utama
df_rules = load_and_clean_rules()

# Kumpulkan semua daftar produk unik hasil kombinasi untuk Opsi Dropdown Filter
unique_products = sorted(list(set(df_rules['Antecedents'].unique()).union(set(df_rules['Consequents'].unique()))))

# Ambil rentang min-max data asli untuk setting batas Slider secara dinamis
min_conf, max_conf = float(df_rules['Confidence'].min()), float(df_rules['Confidence'].max())
min_lift, max_lift = float(df_rules['Lift'].min()), float(df_rules['Lift'].max())

# =========================================================
# LAYOUT HALAMAN (HORIZONTAL LAYOUT SPLIT)
# =========================================================
layout = html.Div([
    
    html.Div([
        html.H2("Market Basket Analysis", style={"fontWeight": "700", "color": "#111827"}),
        html.P("Temukan pola kombinasi pembelian produk konsumen menggunakan algoritma Apriori (Association Rules)", style={"color": "#6B7280", "marginBottom": "0px"})
    ]),
    
    html.Br(),
    
    # AREA ATAS: LIVE FILTER PARAMETERS
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H6("Atur Batas & Fokus Produk", className="mb-0 text-blue")),
                dbc.CardBody([
                    dbc.Row([
                        # Dropdown Multi-Select Produk
                        dbc.Col([
                            html.Label("Fokus Berdasarkan Produk:", className="fw-bold text-secondary mb-1 small"),
                            dcc.Dropdown(
                                id='basket-product-filter',
                                options=[{'label': prod, 'value': prod} for prod in unique_products],
                                multi=True,
                                placeholder="Semua Produk",
                                className="mb-2"
                            ),
                        ], lg=4, md=12),
                        
                        # Slider Dynamic Confidence
                        dbc.Col([
                            html.Label("Minimum Confidence Level:", className="fw-bold text-secondary mb-1 small"),
                            dcc.Slider(
                                id='slider-confidence',
                                min=float(np.floor(min_conf*10)/10), 
                                max=float(np.ceil(max_conf*10)/10), 
                                step=0.05, 
                                value=float(np.floor(min_conf*10)/10),
                                marks={0.1: '10%', 0.5: '50%', 1.0: '100%'},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], lg=4, md=12),
                        
                        # Slider Dynamic Lift
                        dbc.Col([
                            html.Label("Minimum Lift Ratio (Kekuatan Aturan):", className="fw-bold text-secondary mb-1 small"),
                            dcc.Slider(
                                id='slider-lift',
                                min=float(np.floor(min_lift)), 
                                max=float(np.ceil(max_lift)), 
                                step=0.1, 
                                value=float(np.floor(min_lift)),
                                marks={1.0: '1.0x', 3.0: '3.0x', 5.0: '5.0x'},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], lg=4, md=12),
                    ])
                ])
            ], className="shadow-sm mb-4")
        ], width=12)
    ]),

    # AREA KPI (METRICS RINGKASAN DINAMIS)
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Total Aturan Ditemukan", className="card-title text-muted small text-uppercase"),
                    html.H3(id="kpi-total-rules", className="text-primary fw-bold")
                ])
            ], className="shadow-sm mb-4")
        ], lg=4, md=12),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Rata-rata Lift Score", className="card-title text-muted small text-uppercase"),
                    html.H3(id="kpi-avg-lift", className="text-success fw-bold")
                ])
            ], className="shadow-sm mb-4")
        ], lg=4, md=12),

        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Kombinasi Tertinggi (Max Lift)", className="card-title text-muted small text-uppercase"),
                    html.H4(id="kpi-max-rule", className="text-info fw-bold", style={"whiteSpace": "nowrap", "overflow": "hidden", "textOverflow": "ellipsis"})
                ])
            ], className="shadow-sm mb-4")
        ], lg=4, md=12),
    ]),

    # AREA BAWAH (SPLIT HORIZONTAL): SCATTER PLOT KIRI & TABEL KANAN
    dbc.Row([
        # Kolom Kiri: Scatter Plot Aturan Asosiasi (Sesuai kode visualisasi matplotlib terakhir Anda di notebook)
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Scatter Plot Aturan Asosiasi", className="mb-0 text-blue")),
                dbc.CardBody([
                    dcc.Graph(id='graph-basket-scatter', config={'displayModeBar': False})
                ])
            ], className="shadow-sm mb-4")
        ], lg=5, md=12),
        
        # Kolom Kanan: Tabel Detail Data Hasil Analisis
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Rekomendasi Paket Produk (Bundling)", className="mb-0 text-blue")),
                dbc.CardBody([
                    dash_table.DataTable(
                        id='table-basket-rules',
                        columns=[
                            {"name": "Jika Membeli (Antecedents)", "id": "Antecedents"},
                            {"name": "Maka Membeli (Consequents)", "id": "Consequents"},
                            {"name": "Support", "id": "Support", "type": "numeric", "format": {"specifier": ".4f"}},
                            {"name": "Confidence", "id": "Confidence", "type": "numeric", "format": {"specifier": ".4f"}},
                            {"name": "Lift Score", "id": "Lift", "type": "numeric", "format": {"specifier": ".2f"}}
                        ],
                        page_size=6,
                        sort_action="native",
                        filter_action="native",
                        style_header={'backgroundColor': '#f8f9fa', 'fontWeight': 'bold', 'color': '#495057'},
                        style_cell={'textAlign': 'left', 'padding': '10px', 'fontFamily': 'Segoe UI, sans-serif', 'fontSize': '13px'},
                        style_data_conditional=[
                            {
                                'if': {'column_id': 'Lift', 'filter_query': '{Lift} >= 2.0'},
                                'backgroundColor': '#e2f0d9', 'color': '#385723', 'fontWeight': 'bold'
                            }
                        ]
                    )
                ])
            ], className="shadow-sm")
        ], lg=7, md=12)
    ])
], style={
    "padding": "25px",
    "backgroundColor": "#FAFAFB",
    "minHeight": "100vh"
})

# =========================================================
# CALLBACKS MANAGEMENT
# =========================================================
def register_callbacks(app):
    
    @app.callback(
        [Output('kpi-total-rules', 'children'),
         Output('kpi-avg-lift', 'children'),
         Output('kpi-max-rule', 'children'),
         Output('graph-basket-scatter', 'figure'),
         Output('table-basket-rules', 'data')],
        [Input('basket-product-filter', 'value'),
         Input('slider-confidence', 'value'),
         Input('slider-lift', 'value')]
    )
    def update_basket_dashboard(selected_products, current_min_conf, current_min_lift):
        # Jalankan filter data real-time berdasarkan slider threshold
        filtered_df = df_rules[
            (df_rules['Confidence'] >= current_min_conf) & 
            (df_rules['Lift'] >= current_min_lift)
        ].copy()
        
        # Jalankan filter pencarian string produk (jika ada opsi yang dipilih di dropdown)
        if selected_products:
            mask = filtered_df['Antecedents'].apply(lambda x: any(p in x for p in selected_products)) | \
                   filtered_df['Consequents'].apply(lambda x: any(p in x for p in selected_products))
            filtered_df = filtered_df[mask]
            
        filtered_df = filtered_df.sort_values('Lift', ascending=False)
        total_rules = len(filtered_df)
        
        # Hitung Ringkasan Indikator KPI
        avg_lift = f"{filtered_df['Lift'].mean():.2f}x" if total_rules > 0 else "0.00x"
        
        if total_rules > 0:
            top_rule = filtered_df.iloc[0]
            max_rule_text = f"{top_rule['Antecedents']} → {top_rule['Consequents']}"
        else:
            max_rule_text = "N/A"
            
        # Bangun Scatter Plot Interaktif (Sesuai struktur plot sebaran di akhir notebook Anda)
        fig_scatter = go.Figure()
        
        if total_rules > 0:
            fig_scatter.add_trace(go.Scatter(
                x=filtered_df['Support'],
                y=filtered_df['Confidence'],
                mode='markers',
                marker=dict(
                    size=np.clip(filtered_df['Lift'] * 8, 8, 30), # Ukuran bola membesar dinamis sesuai bobot Lift
                    color=filtered_df['Lift'],
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="Lift Ratio")
                ),
                text=[f"Bundling: {ant} → {con}<br>Lift: {lf:.2f}<br>Support: {sp:.4f}" 
                      for ant, con, lf, sp in zip(filtered_df['Antecedents'], filtered_df['Consequents'], filtered_df['Lift'], filtered_df['Support'])],
                hoverinfo='text'
            ))
            
        fig_scatter.update_layout(
            xaxis_title="Support (Seberapa Sering Kombinasi Muncul)",
            yaxis_title="Confidence (Tingkat Kepastian Aturan)",
            height=320,
            margin=dict(l=40, r=20, t=20, b=40),
            template="plotly_white"
        )
        
        return f"{total_rules} Aturan", avg_lift, max_rule_text, fig_scatter, filtered_df.to_dict('records')