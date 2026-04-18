"""
charts.py — Todos os gráficos Plotly para o NZ Agritech Dashboard.
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# ── TEMA ─────────────────────────────────────────────────────────────────────
BG       = "#eff4ef"
CARD     = "#f9fcf7"
GREEN1   = "#2d5a27"
GREEN2   = "#4a8f3f"
GREEN3   = "#6ab04c"
GOLD     = "#d4a017"
GOLD2    = "#f0c040"
CREAM    = "#18301a"
WHITE    = "#ffffff"
GREY     = "#6f816f"
RED      = "#c0392b"
AMBER    = "#e67e22"
PALE_GRN = "#a8d8a8"

BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="IBM Plex Sans, sans-serif", color=CREAM, size=10),
)
AX = dict(showgrid=True, gridcolor="rgba(100,140,100,0.16)",
          zeroline=False, showline=False,
          tickfont=dict(size=9, color=GREY))


def _y_headroom(values, pad=0.15, floor_zero=True):
    arr = pd.Series(values).dropna()
    if arr.empty:
        return None
    ymin = float(arr.min())
    ymax = float(arr.max())
    span = ymax - ymin
    extra = max(span * pad, abs(ymax) * pad if ymax else 1.0)
    low = 0 if floor_zero and ymin >= 0 else ymin - extra * 0.1
    high = ymax + extra
    return [low, high]


def _fig(h=180): 
    f = go.Figure()
    f.update_layout(**BASE, height=h)
    return f

LEGEND = dict(font=dict(size=9, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h")

# ─────────────────────────────────────────────────────────────────────────────
# 1. NZ MAP — sensor network
# ─────────────────────────────────────────────────────────────────────────────
def chart_nz_map(df: pd.DataFrame) -> go.Figure:
    color_map = {"green": GREEN3, "yellow": GOLD, "red": RED}
    fig = go.Figure()
    for status, grp in df.groupby("status"):
        fig.add_trace(go.Scattergeo(
            lat=grp.lat, lon=grp.lon,
            mode="markers",
            marker=dict(size=10, color=color_map[status],
                        line=dict(width=0, color="rgba(0,0,0,0)")),
            name=status.capitalize(),
            text=grp.region + " — " + grp.sensor_type,
            hoverinfo="text",
        ))
    # Region labels
    labels = {
        "Waikato":   (-37.78, 175.28),
        "Hawkes Bay":(-39.65, 176.40),
        "Marlborough":(-41.51,173.50),
        "Canterbury":(-43.53, 171.80),
        "Southland": (-45.87, 167.60),
    }
    for name, (lat, lon) in labels.items():
        fig.add_trace(go.Scattergeo(
            lat=[lat], lon=[lon], mode="text",
            text=[f"<b>{name}</b>"], textfont=dict(size=13, color=WHITE),
            showlegend=False, hoverinfo="skip",
        ))
    fig.update_geos(
        visible=True, showland=True, landcolor=GREEN1,
        showocean=True, oceancolor="#0d1f2d",
        showcoastlines=True, coastlinecolor=GREEN3,
        showcountries=False,
        center=dict(lat=-41.5, lon=173.0),
        projection_scale=6.5,
        lataxis_range=[-47.5, -34.0],
        lonaxis_range=[166.0, 178.5],
        bgcolor="rgba(0,0,0,0)",
        domain=dict(x=[0, 1], y=[0, 1]),
    )
    fig.update_layout(
        **BASE, height=260,
        geo=dict(bgcolor="rgba(0,0,0,0)"),
        legend=dict(
            font=dict(size=8, color=CREAM),
            bgcolor="rgba(249,252,247,0.7)",
            orientation="v",
            x=0.01,
            y=0.99,
            xanchor="left",
            yanchor="top",
        ),
        margin=dict(l=0, r=0, t=0, b=0),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 2. SOIL MOISTURE TREND
# ─────────────────────────────────────────────────────────────────────────────
def chart_soil_moisture(df: pd.DataFrame) -> go.Figure:
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    colors = [GREEN3, GOLD, PALE_GRN, GOLD2, "#88ccaa", "#cc8844"]
    fig = _fig(175)
    for i, (zone, grp) in enumerate(df.groupby("zone")):
        fig.add_trace(go.Scatter(
            x=grp.month, y=grp.moisture, name=zone,
            line=dict(color=colors[i % len(colors)], width=1.5),
            mode="lines",
        ))
    # thresholds
    fig.add_hline(y=80, line_dash="dot", line_color=GOLD,
                  annotation_text="Field capacity", annotation_font_size=8,
                  annotation_font_color=GOLD)
    fig.add_hline(y=30, line_dash="dot", line_color=RED,
                  annotation_text="Wilting point", annotation_font_size=8,
                  annotation_font_color=RED)
    fig.update_layout(
        **BASE,
        height=175,
        xaxis=dict(**AX, categoryorder="array", categoryarray=months),
        yaxis=dict(**AX, ticksuffix="%", range=[0, 100]),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=6, r=6, t=6, b=6),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 3. NDVI HEATMAP
# ─────────────────────────────────────────────────────────────────────────────
def chart_ndvi(df: pd.DataFrame) -> go.Figure:
    pivot = df.pivot(index="paddock", columns="week", values="ndvi")
    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[[0,"#3a1a00"],[0.3,RED],[0.6,GOLD],[1,GREEN3]],
        showscale=True,
        colorbar=dict(thickness=8, tickfont=dict(size=7, color=CREAM),
                      outlinewidth=0, bgcolor="rgba(0,0,0,0)"),
    ))
    fig.update_layout(
        **BASE,
        height=175,
        xaxis=dict(**AX, title=dict(text="Week", font=dict(size=8))),
        yaxis=dict(**AX),
        margin=dict(l=18, r=12, t=6, b=6),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 4. MILK PRODUCTION BAR
# ─────────────────────────────────────────────────────────────────────────────
def chart_milk(df: pd.DataFrame) -> go.Figure:
    df = df.copy()
    df["rolling_avg"] = df.liters.rolling(30, min_periods=1).mean()
    fig = _fig(175)
    fig.add_trace(go.Bar(x=df.day, y=df.liters, name="Daily",
                         marker_color=GREEN2, marker_line_width=0))
    fig.add_trace(go.Scatter(x=df.day, y=df.rolling_avg, name="360d avg",
                             line=dict(color=GOLD, width=1.8, dash="dot"),
                             mode="lines"))
    # Spring/Autumn flush markers
    fig.add_vrect(x0=240, x1=300, fillcolor=f"rgba(212,160,23,0.12)",
                  layer="below", line_width=0,
                  annotation_text="Spring Rush", annotation_font_size=8,
                  annotation_font_color=GOLD)
    fig.add_vrect(x0=60, x1=120, fillcolor=f"rgba(74,143,63,0.12)",
                  layer="below", line_width=0,
                  annotation_text="Autumn Flush", annotation_font_size=8,
                  annotation_font_color=GREEN3)
    fig.update_layout(
        **BASE,
        height=175,
        xaxis=dict(**AX, title=dict(text="Day", font=dict(size=8))),
        yaxis=dict(**AX, ticksuffix="L", range=_y_headroom(pd.concat([df["liters"], df["rolling_avg"]]), pad=0.18)),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 5. PASTURE COVER (area chart — feed demand vs supply)
# ─────────────────────────────────────────────────────────────────────────────
def chart_pasture(df: pd.DataFrame) -> go.Figure:
    fig = _fig(175)
    fig.add_trace(go.Scatter(
        x=df.rotation_day, y=df.feed_supply, name="Feed supply balance",
        fill="tozeroy", fillcolor="rgba(74,143,63,0.3)",
        line=dict(color=GREEN3, width=1.8),
    ))
    fig.add_trace(go.Scatter(
        x=df.rotation_day, y=df.feed_demand, name="Feed demand",
        line=dict(color=GOLD, width=1.8, dash="dot"),
    ))
    fig.update_layout(
        **BASE,
        height=175,
        xaxis=dict(**AX, title=dict(text="Herd rotation cycle", font=dict(size=8))),
        yaxis=dict(**AX, ticksuffix=" kgDM", range=_y_headroom(pd.concat([df["feed_supply"], df["feed_demand"]]), pad=0.18)),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 6. LIVESTOCK WEIGHT GAIN SCATTER
# ─────────────────────────────────────────────────────────────────────────────
def chart_livestock_weight(df: pd.DataFrame) -> go.Figure:
    colors = {"Angus": GREEN3, "Hereford": GOLD, "Friesian": PALE_GRN}
    fig = _fig(175)
    for breed, grp in df.groupby("breed"):
        fig.add_trace(go.Scatter(
            x=grp.time_weeks, y=grp.weight_kg,
            mode="markers", name=breed,
            marker=dict(color=colors[breed], size=5, opacity=0.7),
        ))
    # target line
    x_range = list(range(0, 310, 10))
    fig.add_trace(go.Scatter(
        x=x_range, y=[150 + 0.42*t for t in x_range],
        name="Target", line=dict(color=WHITE, width=1.5, dash="dot"),
        mode="lines",
    ))
    fig.update_layout(
        **BASE,
        height=175,
        xaxis=dict(**AX, title=dict(text="Time (weeks)", font=dict(size=8))),
        yaxis=dict(**AX, ticksuffix=" kg", range=_y_headroom(df["weight_kg"], pad=0.18)),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 7. RAINFALL DISTRIBUTION
# ─────────────────────────────────────────────────────────────────────────────
def chart_rainfall(df: pd.DataFrame) -> go.Figure:
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    fig = _fig(175)
    fig.add_trace(go.Scatter(x=df.month, y=df.actual,
                             name="Actual", line=dict(color=GREEN3, width=2),
                             fill="tozeroy", fillcolor="rgba(74,143,63,0.2)"))
    fig.add_trace(go.Scatter(x=df.month, y=df.long_term_avg,
                             name="Long-term avg", line=dict(color=GOLD, width=1.5, dash="dot")))
    fig.add_trace(go.Scatter(x=df.month, y=df.niwa_forecast,
                             name="NIWA forecast", line=dict(color=PALE_GRN, width=1.5, dash="dash")))
    fig.update_layout(
        **BASE,
        height=175,
        xaxis=dict(**AX, categoryorder="array", categoryarray=months),
        yaxis=dict(**AX, ticksuffix=" mm", range=_y_headroom(pd.concat([df["actual"], df["long_term_avg"], df["niwa_forecast"]]), pad=0.18)),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=6, r=6, t=6, b=6),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 8. SOIL NUTRIENTS HEATMAP
# ─────────────────────────────────────────────────────────────────────────────
def chart_soil_nutrients(df: pd.DataFrame) -> go.Figure:
    pivot = df.pivot(index="paddock", columns="nutrient", values="value")
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
        colorscale=[[0, GREEN1],[0.5, GREEN2],[1, GOLD]],
        showscale=False,
        text=[[f"{v:.0f}" for v in row] for row in pivot.values],
        texttemplate="%{text}", textfont=dict(size=8, color=WHITE),
    ))
    fig.update_layout(**BASE, height=175,
                      xaxis=dict(**AX), yaxis=dict(**AX),
                      margin=dict(l=60, r=6, t=20, b=6))
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 9. WATER USAGE EFFICIENCY
# ─────────────────────────────────────────────────────────────────────────────
def chart_water_eff(df: pd.DataFrame) -> go.Figure:
    fig = _fig(175)
    fig.add_trace(go.Scatter(x=df.month, y=df.irrigation_vol,
                             name="Irrigation volume",
                             line=dict(color=GREEN3, width=1.8),
                             yaxis="y"))
    fig.add_trace(go.Scatter(x=df.month, y=df.crop_output_ratio,
                             name="Crop output ratio",
                             line=dict(color=GOLD, width=1.8, dash="dot"),
                             yaxis="y2"))
    fig.update_layout(
        **BASE,
        height=175,
        yaxis=dict(**AX, ticksuffix=" ML", range=_y_headroom(df["irrigation_vol"], pad=0.18)),
        yaxis2=dict(overlaying="y", side="right", showgrid=False, zeroline=False, showline=False, tickfont=dict(size=8, color=GREY)),
        xaxis=dict(**AX),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=6, r=6, t=6, b=6),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 10. CARBON EMISSIONS DONUT (x2: by category and by scope)
# ─────────────────────────────────────────────────────────────────────────────
def chart_carbon_category(df: pd.DataFrame) -> go.Figure:
    colors = [GREEN2, GREEN3, GOLD, GOLD2, PALE_GRN, "#cc8844", GREY]
    fig = go.Figure(go.Pie(
        labels=df.category, values=df.value, hole=0.55,
        marker=dict(colors=colors[:len(df)], line=dict(color=CARD, width=1.5)),
        textfont=dict(size=8, color=WHITE),
    ))
    fig.update_layout(**BASE, height=190,
                      legend=dict(font=dict(size=8,color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="v", x=1.0, y=0.5),
                      margin=dict(l=0, r=90, t=20, b=0))
    return fig

def chart_carbon_scope(df: pd.DataFrame) -> go.Figure:
    scope_totals = df.groupby("scope")["value"].sum().reset_index()
    colors_scope = [GREEN3, GOLD, PALE_GRN]
    fig = go.Figure(go.Pie(
        labels=scope_totals.scope, values=scope_totals.value, hole=0.55,
        marker=dict(colors=colors_scope, line=dict(color=CARD, width=1.5)),
        textfont=dict(size=8, color=WHITE),
    ))
    fig.update_layout(**BASE, height=190,
                      legend=dict(font=dict(size=8,color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="v", x=1.0, y=0.5),
                      margin=dict(l=0, r=90, t=20, b=0))
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 11. PEST & DISEASE RISK HEATMAP
# ─────────────────────────────────────────────────────────────────────────────
def chart_pest(df: pd.DataFrame) -> go.Figure:
    pivot = df.pivot(index="pest", columns="season", values="risk_level")
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
        colorscale=[[0,"#1a3a1a"],[0.4,GOLD],[0.7,AMBER],[1,RED]],
        showscale=True,
        colorbar=dict(thickness=8, title=dict(text="Alert level", font=dict(size=8, color=CREAM)),
                      tickfont=dict(size=7, color=CREAM),
                      outlinewidth=0),
        text=[[f"{v:.2f}" for v in row] for row in pivot.values],
        texttemplate="%{text}", textfont=dict(size=8, color=WHITE),
    ))
    fig.update_layout(**BASE, height=190,
                      xaxis=dict(**AX), yaxis=dict(**AX),
                      margin=dict(l=100, r=40, t=20, b=6))
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 12. FARM REVENUE WATERFALL
# ─────────────────────────────────────────────────────────────────────────────
def chart_farm_revenue(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure(go.Waterfall(
        orientation="v",
        measure=df.measure.tolist(),
        x=df.label.tolist(),
        y=df.value.tolist(),
        connector=dict(line=dict(color="rgba(255,255,255,0.2)", width=0.8)),
        increasing=dict(marker=dict(color=GREEN2)),
        decreasing=dict(marker=dict(color=RED)),
        totals=dict(marker=dict(color=GOLD)),
        textposition="outside",
        text=[f"${abs(v)}" for v in df.value],
        textfont=dict(size=8, color=CREAM),
    ))
    fig.update_layout(
        **BASE,
        height=190,
        xaxis=dict(showgrid=True, gridcolor="rgba(100,140,100,0.2)", zeroline=False, showline=False, tickfont=dict(size=7, color=GREY)),
        yaxis=dict(**AX, tickprefix="$", range=_y_headroom(df["value"], pad=0.2)),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 13. FERTILIZER vs YIELD SCATTER
# ─────────────────────────────────────────────────────────────────────────────
def chart_fertilizer(df: pd.DataFrame) -> go.Figure:
    fig = _fig(190)
    fig.add_trace(go.Scatter(
        x=df.application_rate, y=df.yield_response,
        mode="markers", name="Observations",
        marker=dict(color=GREEN3, size=5, opacity=0.7),
    ))
    # response curve
    x_curve = np.linspace(0, 200, 100)
    y_curve  = 800 + 4*x_curve - 0.015*x_curve**2
    fig.add_trace(go.Scatter(x=x_curve, y=y_curve, name="Response curve",
                             line=dict(color=GOLD, width=2), mode="lines"))
    # economic optimum
    opt_x = 4 / (2 * 0.015)
    opt_y = 800 + 4*opt_x - 0.015*opt_x**2
    fig.add_vline(x=opt_x, line_dash="dash", line_color=PALE_GRN,
                  annotation_text="Economic optimum", annotation_font_size=8,
                  annotation_font_color=PALE_GRN)
    fig.update_layout(
        **BASE,
        height=190,
        xaxis=dict(**AX, title=dict(text="Application rate (N20)", font=dict(size=8))),
        yaxis=dict(**AX, title=dict(text="Yield (kg/ha)", font=dict(size=8)), range=_y_headroom(pd.concat([df["yield_response"], pd.Series(y_curve)]), pad=0.2)),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 14. EXPORT VOLUME BAR
# ─────────────────────────────────────────────────────────────────────────────
def chart_exports(df: pd.DataFrame) -> go.Figure:
    fig = _fig(190)
    fig.add_trace(go.Bar(
        x=df.commodity, y=df.volume_kt,
        marker_color=[GREEN3, GREEN2, GOLD, GOLD2, PALE_GRN, "#88aacc","#cc8844"],
        marker_line_width=0,
    ))
    fig.update_layout(
        **BASE,
        height=190,
        xaxis=dict(**AX),
        yaxis=dict(**AX, ticksuffix=" kt", range=_y_headroom(df["volume_kt"], pad=0.18)),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 15. FEED CONVERSION RADAR
# ─────────────────────────────────────────────────────────────────────────────
def chart_feed_radar(df: pd.DataFrame) -> go.Figure:
    dims = df.dimension.unique().tolist()
    colors = [GREEN3, GOLD, PALE_GRN, AMBER, "#88ccaa"]
    fig = go.Figure()
    for i, (ent, grp) in enumerate(df.groupby("enterprise")):
        vals = grp.set_index("dimension").reindex(dims).score.tolist()
        vals_closed = vals + [vals[0]]
        fig.add_trace(go.Scatterpolar(
            r=vals_closed, theta=dims + [dims[0]],
            name=ent, fill="toself",
            fillcolor=f"rgba{tuple(list(bytes.fromhex(colors[i%len(colors)][1:])) + [30])}",
            line=dict(color=colors[i % len(colors)], width=1.5),
        ))
    fig.update_layout(
        **BASE,
        height=200,
        polar=dict(
            domain=dict(x=[0.02, 0.72], y=[0.06, 0.98]),
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0,100], tickfont=dict(size=7, color=GREY), gridcolor="rgba(100,140,100,0.2)"),
            angularaxis=dict(tickfont=dict(size=8, color=CREAM)),
        ),
        legend=dict(
            font=dict(size=8, color=CREAM),
            bgcolor="rgba(0,0,0,0)",
            orientation="v",
            x=0.99,
            y=0.5,
            xanchor="right",
            yanchor="middle",
        ),
        margin=dict(l=4, r=4, t=8, b=4),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 16. PADDOCK ROTATION GANTT
# ─────────────────────────────────────────────────────────────────────────────
def chart_paddock_gantt(df: pd.DataFrame) -> go.Figure:
    activity_colors = {
        "Grazing interval":    GREEN3,
        "Rest period":         GOLD,
        "Nitrogen application": PALE_GRN,
    }
    fig = _fig(220)
    for act, color in activity_colors.items():
        subset = df[df.activity == act]
        for _, row in subset.iterrows():
            fig.add_trace(go.Bar(
                x=[row.end_day - row.start_day],
                y=[row.paddock],
                base=row.start_day,
                orientation="h",
                marker=dict(color=color, line_width=0),
                name=act,
                showlegend=bool(row.name == subset.index[0]),
                legendgroup=act,
            ))
    fig.update_layout(
        **BASE,
        height=220,
        barmode="overlay",
        xaxis=dict(**AX, title=dict(text="90-day rolling window", font=dict(size=8))),
        yaxis=dict(tickfont=dict(size=7, color=GREY), showgrid=False, zeroline=False, autorange="reversed"),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 17. LIVESTOCK HEALTH EVENTS (dot plot)
# ─────────────────────────────────────────────────────────────────────────────
def chart_livestock_health(df: pd.DataFrame) -> go.Figure:
    fig = _fig(185)
    fig.add_trace(go.Scatter(
        x=df.per_wab, y=df.event, mode="markers",
        marker=dict(color=GOLD, size=10, symbol="circle"),
        name="Events",
    ))
    fig.add_trace(go.Scatter(
        x=df.drenching, y=df.event, mode="markers",
        marker=dict(color=GREEN3, size=10, symbol="circle"),
        name="Drenching",
    ))
    fig.update_layout(
        **BASE,
        height=185,
        xaxis=dict(**AX, title=dict(text="Per wab", font=dict(size=8))),
        yaxis=dict(tickfont=dict(size=8, color=GREY), showgrid=False),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 18. GROSS MARGIN PER ENTERPRISE
# ─────────────────────────────────────────────────────────────────────────────
def chart_gross_margin(df: pd.DataFrame) -> go.Figure:
    colors = [GREEN2, GOLD, "#4a6a30", GOLD2]
    fig = _fig(200)
    categories  = df.category.unique()
    for i, cat in enumerate(categories):
        sub = df[df.category == cat]
        fig.add_trace(go.Bar(
            x=sub.enterprise, y=sub.value,
            name=cat, marker_color=colors[i % len(colors)],
            marker_line_width=0,
        ))
    fig.update_layout(
        **BASE,
        height=200,
        barmode="stack",
        xaxis=dict(**AX, tickangle=0),
        yaxis=dict(**AX, tickprefix="$", range=_y_headroom(df.groupby("enterprise")["value"].sum(), pad=0.18)),
        legend=dict(font=dict(size=8, color=CREAM), bgcolor="rgba(0,0,0,0)", orientation="h", x=0, y=1.1),
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig
