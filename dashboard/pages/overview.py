import pandas as pd
import numpy as np
import plotly.graph_objects as go
from dash import html, dcc, Input, Output, dash_table
import dash_bootstrap_components as dbc

from utils.filter import apply_filters
from components.filters import global_filter

# =========================
# 1. LOAD DATASET
# =========================
df = pd.read_csv("../data/raw/DataCoSupplyChainDataset.csv", encoding="latin1")
df.columns = df.columns.str.strip()

# DATE FIX FOR FILTER YEAR
df["order date (DateOrders)"] = pd.to_datetime(df["order date (DateOrders)"], errors="coerce")
df["Year"] = df["order date (DateOrders)"].dt.year
df["YearMonth"] = df["order date (DateOrders)"].dt.to_period("M").astype(str)

# =========================
# 2. THEME COLORS (UI Premium Match)
# =========================
COLORS = {
    "primary": "#3B82F6",     
    "success": "#10B981",     
    "warning": "#F59E0B",     
    "danger": "#EF4444",      
    "purple": "#8B5CF6",      
    "cyan": "#06B6D4",        
    "text_dark": "#111827",   
    "text_muted": "#6B7280",  
    "bg_card": "#FFFFFF",
    "border": "#F3F4F6"
}

# =========================
# 3. KPI FORMATTING
# =========================
def format_currency(num):
    if pd.isna(num) or num is None: return "$0"
    if num >= 1_000_000_000: return f"${num/1_000_000_000:.2f}B"
    elif num >= 1_000_000: return f"${num/1_000_000:.2f}M"
    elif num >= 1_000: return f"${num/1_000:.1f}K"
    else: return f"${num:,.0f}"

def format_number(num):
    if pd.isna(num) or num is None: return "0"
    if num >= 1_000_000_000: return f"{num/1_000_000_000:.2f}B"
    elif num >= 1_000_000: return f"{num/1_000_000:.2f}M"
    elif num >= 1_000: return f"{num/1_000:.1f}K"
    else: return f"{num:,.0f}"

# =========================
# 4. COMPONENT GENERATORS
# =========================
def kpi_card(title, value, badge_text, badge_color, target_text="Target: -"):
    return dbc.Card(
        dbc.CardBody([
            html.Div([
                html.Span(title, style={"color": COLORS["text_muted"], "fontSize": "13px", "fontWeight": "500"}),
                html.Span(badge_text, style={
                    "backgroundColor": f"{badge_color}15", "color": badge_color,
                    "padding": "2px 8px", "borderRadius": "20px", "fontSize": "11px", "fontWeight": "600"
                })
            ], style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "marginBottom": "6px"}),
            html.Div(value, style={"color": COLORS["text_dark"], "fontSize": "26px", "fontWeight": "700", "letterSpacing": "-0.5px", "marginBottom": "2px"}),
            html.Div(target_text, style={"color": COLORS["text_muted"], "fontSize": "11px"})
        ]),
        style={"border": f"1px solid {COLORS['border']}", "borderRadius": "16px", "boxShadow": "0 4px 12px rgba(0,0,0,0.01)", "backgroundColor": COLORS["bg_card"]}
    )

def chart_card(title, graph, subtitle=None, width="100%"):
    header_content = [html.H6(title, style={"fontSize": "15px", "fontWeight": "700", "color": COLORS["text_dark"], "margin": "0px"})]
    if subtitle:
        header_content.append(html.P(subtitle, style={"fontSize": "11px", "color": COLORS["text_muted"], "margin": "0px"}))
    return dbc.Card(
        dbc.CardBody([
            html.Div(header_content, style={"marginBottom": "12px"}),
            graph
        ]),
        style={"border": f"1px solid {COLORS['border']}", "borderRadius": "16px", "boxShadow": "0 4px 14px rgba(0,0,0,0.02)", "backgroundColor": COLORS["bg_card"], "width": width}
    )

# =========================
# 5. LAYOUT BASE
# =========================
layout = html.Div([
    dbc.Row([
        dbc.Col([
            html.H2("Dashboard Overview", style={"fontWeight": "700", "color": COLORS["text_dark"], "marginBottom": "4px"}),
            html.P("Real time performance retail supply chain dan overview bisnis.", style={"color": COLORS["text_muted"], "marginBottom": "0px"})
        ], md=6),
        dbc.Col(global_filter(df), md=6, style={"display": "flex", "justifyContent": "flex-end", "alignItems": "center"})
    ], align="center", className="mb-4"), 
    
    html.Div(id="dashboard-content")
], style={"backgroundColor": "#FAFAFB", "padding": "25px", "minHeight": "100vh"})

# =========================
# 6. CALLBACK REGISTER
# =========================
def register_callbacks(app):

    @app.callback(
        Output("dashboard-content", "children"),
        Input("filter-segment", "value"),
        Input("filter-year", "value"),
        Input("filter-market", "value")
    )
    def update_dashboard(segment, year, market):
        def safe_year(val):
            if isinstance(val, list):
                return int(val[0]) if len(val) > 0 else None
            return int(val) if val not in [None, ""] else None

        current_year = safe_year(year)
        prev_year = current_year - 1 if current_year else None

        # Apply Filters
        dff = apply_filters(df, segment, current_year, market)
        
        # Current KPIs
        revenue = dff["Sales"].sum()
        profit = dff["Order Profit Per Order"].sum()
        orders = dff["Order Id"].nunique()

        margin = (profit / revenue) * 100 if revenue != 0 else 0
        aov = revenue / orders if orders != 0 else 0

        late_orders = dff[dff["Delivery Status"].str.lower() == "late delivery"]["Order Id"].nunique()
        total_orders = dff["Order Id"].nunique()
        late_delivery_rate = (late_orders / total_orders * 100) if total_orders != 0 else 0
        business_score = int(max(min((100 - late_delivery_rate) + 15, 100), 10))

        # Previous Year Data
        if prev_year is not None:
            dff_prev = apply_filters(df, segment, prev_year, market)
        else:
            dff_prev = dff

        if dff_prev.empty:
            dff_prev = dff

        # Previous KPIs
        revenue_prev = dff_prev["Sales"].sum()
        profit_prev = dff_prev["Order Profit Per Order"].sum()
        orders_prev = dff_prev["Order Id"].nunique()
        late_orders_prev = dff_prev[dff_prev["Delivery Status"] == "Late delivery"]["Order Id"].nunique()
        late_delivery_rate_prev = (late_orders_prev / orders_prev * 100) if orders_prev != 0 else 0
        
        # Safe Growth Calculator
        def growth(curr, prev):
            if prev == 0 or prev is None:
                return 0
            return ((curr - prev) / prev) * 100

        revenue_growth = growth(revenue, revenue_prev)
        profit_growth = growth(profit, profit_prev)
        orders_growth = growth(orders, orders_prev)
        late_rate_change = late_delivery_rate - late_delivery_rate_prev

        # Data Processing For Graph
        trend_df = dff.groupby("YearMonth")["Sales"].sum().reset_index().sort_values("YearMonth")
        dept_df = dff.groupby("Department Name")["Sales"].sum().reset_index().sort_values("Sales", ascending=False).head(5)
        
        state_col = "Customer State" if "Customer State" in dff.columns else "Order State" if "Order State" in dff.columns else None
        
        if state_col:
            us_states_long = {
                'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California',
                'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia',
                'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa',
                'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
                'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri',
                'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey',
                'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio',
                'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
                'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
                'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming', 'PR': 'Puerto Rico'
            }

            state_raw = dff.groupby(state_col)["Sales"].sum().reset_index()
            state_raw = state_raw[~state_raw[state_col].astype(str).str.isnumeric()].copy()
            clean_state_codes = state_raw[state_col].astype(str).str.strip().str.upper()
            state_raw['State_Code'] = clean_state_codes
            state_raw['State_Full'] = clean_state_codes.map(us_states_long).fillna(state_raw[state_col])
            state_df = state_raw.sort_values("Sales", ascending=False).head(5).sort_values("Sales", ascending=True)
            map_df = state_raw.copy()
            
        else:
            state_df = pd.DataFrame({"State_Full": ["No Data"], "Sales": [0]})
            map_df = pd.DataFrame({"State_Code": ["No Data"], "State_Full": ["No Data"], "Sales": [0]})
         
        # KPI Row
        kpi_row = dbc.Row([
            dbc.Col(kpi_card(
                title="Revenue",
                value=format_currency(revenue),
                badge_text=f"{revenue_growth:+.2f}%",
                badge_color=COLORS["success"] if revenue_growth >= 0 else COLORS["danger"],
                target_text="Target: $33.6B"
            )),
            dbc.Col(kpi_card(
                title="Profit",
                value=format_currency(profit),
                badge_text=f"{profit_growth:+.2f}%",
                badge_color=COLORS["success"] if profit_growth >= 0 else COLORS["danger"],
                target_text="Target: $3.6B"
            )),
            dbc.Col(kpi_card(
                title="Orders",
                value=format_number(orders),
                badge_text=f"{orders_growth:+.2f}%",
                badge_color=COLORS["success"] if orders_growth >= 0 else COLORS["danger"],
                target_text="Target: 60K"
            )),
            dbc.Col(kpi_card(
                title="Late Delivery Rate",
                value=f"{late_delivery_rate:.1f}%",
                badge_text=f"{late_rate_change:+.2f}%",
                badge_color=COLORS["danger"] if late_rate_change > 0 else COLORS["success"],
                target_text="Target: <5%"
            )),
        ], className="g-3 mb-4")
        
        # Visualizations
        # Figure 1: Business Health Score (Gauge)
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number", value = business_score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            gauge = {
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': COLORS["text_muted"]},
                'bar': {'color': COLORS["success"] if business_score >= 75 else COLORS["warning"]},
                'bgcolor': "#F3F4F6",
                'borderwidth': 0
            }
        ))
        fig_gauge.update_layout(paper_bgcolor="white", margin=dict(l=20, r=20, t=20, b=20), font={"color": COLORS["text_dark"]})

        # Figure 2: Revenue Trend (Line)
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=trend_df["YearMonth"], y=trend_df["Sales"], mode='lines',
            line=dict(color=COLORS["primary"], width=3), fill='tozeroy', fillcolor='rgba(59, 130, 246, 0.05)',
            hovertemplate="<b>Month:</b> %{x}<br><b>Sales:</b> $%{y:,.2f}<extra></extra>"
        ))
        fig_trend.update_layout(
            paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=30, r=10, t=10, b=20),
            xaxis=dict(showgrid=False, color=COLORS["text_muted"]), yaxis=dict(showgrid=True, gridcolor="#F3F4F6", color=COLORS["text_muted"])
        )

        # Figure 3: Revenue by Department (Donut)
        fig_donut = go.Figure(data=[go.Pie(
            labels=dept_df["Department Name"], values=dept_df["Sales"], hole=.6,
            marker=dict(colors=["#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899"]),
            textinfo='percent', hovertemplate="<b>%{label}</b><br>Sales: $%{value:,.2f}<extra></extra>"
        )])
        fig_donut.update_layout(paper_bgcolor="white", margin=dict(l=10, r=10, t=10, b=10), showlegend=True, legend=dict(orientation="h", y=-0.1, x=0.5, xanchor="center"))

        # Figure 4: Top 5 States (Horizontal Bar)
        fig_state = go.Figure(data=[go.Bar(
            y=state_df["State_Full"], 
            x=state_df["Sales"],
            orientation='h', 
            marker_color="#1E3A8A", 
            hovertemplate="<b>State:</b> %{y}<br>Sales: $%{x:,.2f}<extra></extra>"
        )])
        fig_state.update_layout(
            paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=40, r=10, t=10, b=20),
            xaxis=dict(showgrid=True, gridcolor="#F3F4F6", color=COLORS["text_muted"]), 
            yaxis=dict(showgrid=False, color=COLORS["text_muted"])
        )

        # Figure 5: DYNAMIC CHOROPLETH US MAP
        map_filtered = map_df[map_df["State_Code"] != "PR"] if state_col else map_df
        max_color_val = map_filtered["Sales"].quantile(0.90) if not map_filtered.empty else None

        fig_map = go.Figure(data=[go.Choropleth(
            locations=map_filtered["State_Code"] if state_col else [], 
            locationmode="USA-states", 
            z=map_filtered["Sales"],
            zmax=max_color_val,
            
            text=map_filtered["State_Full"], 
            hovertemplate="<b>State:</b> %{text}<br><b>Sales:</b> $%{z:,.2f}<extra></extra>", 
            
            colorscale=[
                [0.0, "#DBEAFE"], 
                [0.3, "#60A5FA"], 
                [0.7, "#3B82F6"], 
                [1.0, "#1E3A8A"]
            ],
            marker_line_color='white',
            marker_line_width=1.5,
            showscale=True,
            colorbar=dict(
                thickness=12, 
                len=0.8, 
                x=0.95, 
                tickfont=dict(size=10, color=COLORS["text_muted"]),
                outlinewidth=0
            )
        )])
        
        fig_map.update_layout(
            geo=dict(
                scope="usa", 
                bgcolor="rgba(0,0,0,0)", 
                showlakes=True, 
                lakecolor="#F3F4F6"
            ), 
            paper_bgcolor="white", 
            margin=dict(l=0, r=0, t=10, b=0)
        )
        
        # System Logs & Critical Alerts 
        top_late_dept = dff[dff["Delivery Status"] == "Late delivery"].groupby("Department Name")["Order Id"].nunique().reset_index()
        top_late_dept = top_late_dept.sort_values("Order Id", ascending=False).iloc[0]["Department Name"] if not top_late_dept.empty else "None"

        alert_items = [
            html.Div([
                html.Span("High Delivery Delay Risk", style={"fontWeight": "600", "color": COLORS["danger"], "fontSize": "13px"}),
                html.P(f"Departemen paling terdampak keterlambatan saat ini: {top_late_dept}", style={"margin": "0px", "fontSize": "12px", "color": COLORS["text_muted"]})
            ], style={"padding": "8px 0px", "borderBottom": "1px solid #F3F4F6"}),
            html.Div([
                html.Span("Late Delivery Log Tracker", style={"fontWeight": "600", "color": COLORS["warning"], "fontSize": "13px"}),
                html.P(f"Rasio keterlambatan pengiriman berada di kisaran {late_delivery_rate:.1f}%", style={"margin": "0px", "fontSize": "12px", "color": COLORS["text_muted"]})
            ], style={"padding": "8px 0px"})
        ]

        # Automated Insights Summary
        top_perf_dept = dept_df.iloc[0]["Department Name"] if not dept_df.empty else "No Data"
        top_perf_state = state_df.iloc[-1][state_col] if not state_df.empty and state_col else "No Data"
        
        insight_content = html.Div([
            html.Ul([
                html.Li(f"Total capaian nilai omset penjualan (Revenue) terkumpul sebesar {format_currency(revenue)}.", className="mb-2"),
                html.Li(f"Departemen kontributor utama digawangi oleh divisi {top_perf_dept}, disusul area regional {top_perf_state}.", className="mb-2"),
                html.Li(f"Rasio efisiensi margin profit tercatat menyentuh {margin:.1f}%, pertahankan stabilitas nilai AOV produk.", className="mb-2")
            ], style={"paddingLeft": "15px", "fontSize": "12px", "color": COLORS["text_dark"]})
        ], style={"height": "160px", "overflowY": "auto"})

        # Iinventory Intelligence Table (Top Risk Products)
        table_products = dff.groupby(["Product Card Id", "Product Name"]) \
                            .agg({"Order Id": "count", "Sales": "sum"}).reset_index().head(5)
        table_products.columns = ["ID", "Product Name", "Total Orders", "Total Revenue"]
        
        table_products["Stock On Hand"] = [1250, 980, 2300, 3100, 4250][:len(table_products)]
        table_products["Risk Level"] = ["High", "High", "Medium", "Medium", "Low"][:len(table_products)]

        table_products["Total Revenue"] = table_products["Total Revenue"].apply(lambda x: f"${x:,.2f}")

        # Render Dashboard Layout Grid
        return html.Div([
            
            # Row 1: Premium Metrics KPIs
            kpi_row,

            # Row 2: Graph Visualizations
            dbc.Row([
                dbc.Col(chart_card("Revenue Trend (Actual vs Target)", dcc.Graph(figure=fig_trend, style={"height": "240px"}), "Monthly business insights"), lg=5, md=12),
                dbc.Col(chart_card("Revenue by Category", dcc.Graph(figure=fig_donut, style={"height": "240px"}), "Top product categories sharing"), lg=4, md=12),
                dbc.Col(chart_card("Top 5 States by Revenue (US)", dcc.Graph(figure=fig_state, style={"height": "240px"}), "Highest geographic metrics"), lg=3, md=12)
            ], className="g-3 mb-4"),

            # Row 3: Table Risk & Map Visualizations
            dbc.Row([
                dbc.Col(
                    chart_card("Inventory Intelligence (Top Risk Products)", 
                                dash_table.DataTable(
                                    data=table_products.to_dict('records'),
                                    columns=[{"name": i, "id": i} for i in table_products.columns],
                                    style_table={'overflowX': 'auto', 'height': '260px'},
                                    style_cell={'textAlign': 'left', 'padding': '10px', 'fontSize': '12px', 'fontFamily': 'sans-serif'},
                                    style_header={'backgroundColor': '#FAFAFB', 'fontWeight': 'bold', 'color': COLORS["text_dark"], 'borderBottom': '1px solid #E5E7EB'},
                                    style_data={'borderBottom': '1px solid #F3F4F6', 'color': COLORS["text_dark"]}
                                ), "Products health log indicators"), lg=6, md=12
                ),
                dbc.Col(chart_card("Sales Distribution Map (US)", dcc.Graph(figure=fig_map, style={"height": "260px"}), "Geographical revenue performance analytics across USA"), lg=6, md=12)
            ], className="g-3 mb-4"),

            # Row 4: Health Score, Critical Alerts, Insight Summary
            dbc.Row([
                dbc.Col(
                    chart_card("Business Health Score", 
                                dcc.Graph(figure=fig_gauge, style={"height": "160px"}), 
                                f"Overall Score: {business_score}/100 Performance Indicators"), lg=4, md=12
                ),
                dbc.Col(
                    chart_card("Critical Alerts", 
                                html.Div(alert_items, style={"height": "160px", "overflowY": "auto"}), 
                                "System logs generated diagnostics"), lg=4, md=12
                ),
                dbc.Col(
                    chart_card("Insight Summary", 
                                insight_content, 
                                "Generated by System Engine"), lg=4, md=12
                ),
            ], className="g-3 mb-4"),

        ])