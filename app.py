"""
NZ Agritech Smart Farming Operations Dashboard.
Run with: python app.py
"""

from __future__ import annotations

import dash
import pandas as pd
from dash import dcc, html

from data.queries import (
    get_carbon,
    get_compliance,
    get_exports,
    get_farm_revenue,
    get_feed_conv,
    get_fertilizer,
    get_gross_margin,
    get_kpis,
    get_livestock_health,
    get_livestock_weight,
    get_milk,
    get_ndvi,
    get_paddock_rotation,
    get_pasture,
    get_pest,
    get_rainfall,
    get_sensors,
    get_soil_moisture,
    get_soil_nutrients,
    get_water_eff,
    get_weather,
)
from components.charts import (
    chart_carbon_category,
    chart_carbon_scope,
    chart_exports,
    chart_farm_revenue,
    chart_feed_radar,
    chart_fertilizer,
    chart_gross_margin,
    chart_livestock_health,
    chart_livestock_weight,
    chart_milk,
    chart_ndvi,
    chart_nz_map,
    chart_paddock_gantt,
    chart_pasture,
    chart_pest,
    chart_rainfall,
    chart_soil_moisture,
    chart_soil_nutrients,
    chart_water_eff,
)


TODAY = pd.Timestamp("2026-03-30")
DEFAULT_END = TODAY.normalize()
MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

app = dash.Dash(__name__, title="NZ Agritech Dashboard")
server = app.server

GRAPH_CONFIG = {
    "displayModeBar": False,
    "displaylogo": False,
    "responsive": True,
    "scrollZoom": True,
    "doubleClick": "reset+autosize",
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "toggleSpikelines"],
}


def with_month_dates(df: pd.DataFrame, month_col: str = "month") -> pd.DataFrame:
    month_dates = pd.date_range(end=DEFAULT_END, periods=12, freq="MS")
    out = df.copy()
    out["date"] = out[month_col].map({m: d for m, d in zip(MONTH_ORDER, month_dates)})
    return out


def load_data() -> dict[str, pd.DataFrame]:
    milk = get_milk().copy()
    milk["date"] = pd.date_range(end=DEFAULT_END, periods=len(milk), freq="D")

    ndvi = get_ndvi().copy()
    ndvi_dates = pd.date_range(end=DEFAULT_END, periods=ndvi["week"].nunique(), freq="W")
    ndvi["date"] = ndvi["week"].map({w: d for w, d in zip(sorted(ndvi["week"].unique()), ndvi_dates)})

    pasture = get_pasture().copy()
    pasture["date"] = pd.date_range(end=DEFAULT_END, periods=len(pasture), freq="D")

    water_eff = get_water_eff().copy()
    water_eff["date"] = pd.date_range(end=DEFAULT_END, periods=len(water_eff), freq="MS")

    rainfall = with_month_dates(get_rainfall())
    soil_moisture = with_month_dates(get_soil_moisture())

    return {
        "kpi": get_kpis().copy(),
        "soil_moisture": soil_moisture,
        "ndvi": ndvi,
        "milk": milk,
        "pasture": pasture,
        "livestock_weight": get_livestock_weight().copy(),
        "rainfall": rainfall,
        "soil_nutrients": get_soil_nutrients().copy(),
        "water_eff": water_eff,
        "carbon": get_carbon().copy(),
        "pest": get_pest().copy(),
        "revenue": get_farm_revenue().copy(),
        "fertilizer": get_fertilizer().copy(),
        "exports": get_exports().copy(),
        "weather": get_weather().copy(),
        "feed": get_feed_conv().copy(),
        "gantt": get_paddock_rotation().copy(),
        "health": get_livestock_health().copy(),
        "gross_margin": get_gross_margin().copy(),
        "compliance": get_compliance().copy(),
        "sensors": get_sensors().copy(),
    }


DATA = load_data()


def format_kpi_value(metric: str, value: float, unit: str) -> str:
    if unit == "M NZD":
        return f"${value:.0f}M"
    if unit == "%":
        return f"{value:.1f}%"
    if unit in ("C", "°C", "Â°C", "Ã‚Â°C", "Ãƒâ€šÃ‚Â°C", "ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â°C"):
        return f"{value:.1f}°C"
    if unit == "NZD/kgMS":
        return f"${value:.1f}"
    if unit == "kgDM/ha":
        return f"{value:.0f}"
    if unit in ("hectares", "head", "online", "liters"):
        return f"{value:,.0f}"
    if metric == "Average NDVI":
        return f"{value:.2f}"
    return f"{value:.1f}" if value < 100 else f"{value:.0f}"


def graph(chart_id: str, figure, height: int):
    return dcc.Graph(
        id=chart_id,
        figure=figure,
        config=GRAPH_CONFIG,
        className="panel-graph",
        style={"height": "100%", "minHeight": 0},
    )


def menu_for(chart_id: str):
    return html.Details(
        [
            html.Summary("⋯", className="panel-menu-summary"),
            html.Div(
                [
                    html.Button("Zoom In", className="panel-menu-action", **{"data-action": "zoom-in", "data-target": chart_id}),
                    html.Button("Zoom Out", className="panel-menu-action", **{"data-action": "zoom-out", "data-target": chart_id}),
                    html.Button("Reset Zoom", className="panel-menu-action", **{"data-action": "reset", "data-target": chart_id}),
                    html.Button("Download PNG", className="panel-menu-action", **{"data-action": "png", "data-target": chart_id}),
                    html.Button("Export CSV", className="panel-menu-action", **{"data-action": "csv", "data-target": chart_id}),
                    html.Button("Expand chart", className="panel-menu-action", **{"data-action": "expand", "data-target": chart_id}),
                ],
                className="panel-menu-dropdown",
            ),
        ],
        className="panel-menu",
    )


def panel(title: str, body, chart_id: str | None = None, classes: str = ""):
    header_children = [html.Div(title, className="panel-title")]
    if chart_id:
        header_children.append(menu_for(chart_id))
    return html.Section(
        [html.Div(header_children, className="panel-header"), html.Div(body, className="panel-body")],
        className=f"dash-panel {classes}".strip(),
    )


def kpi_card(row: pd.Series):
    return html.Div(
        [
            html.Div([html.Span(row["icon"], className="kpi-icon"), html.Div(row["metric"], className="kpi-label")], className="kpi-head"),
            html.Div(format_kpi_value(row["metric"], row["value"], row["unit"]), className="kpi-value"),
            html.Div(row["unit"], className="kpi-unit"),
        ],
        className="kpi-card",
    )


def weather_table(df: pd.DataFrame):
    rows = [html.Tr([html.Th("Region"), html.Th("Wind speed"), html.Th("Temp"), html.Th("Dew"), html.Th("UV index")])]
    for _, row in df.iterrows():
        rows.append(
            html.Tr(
                [
                    html.Td(row["station"]),
                    html.Td(f"{row['wind_speed']:+.0f}°"),
                    html.Td(f"{row['temp']:.0f}°C"),
                    html.Td(f"{row['dew']:.0f}"),
                    html.Td(f"{row['uv_index']:.0f}"),
                ]
            )
        )
    return html.Table(rows, className="weather-table")


def compliance_table(df: pd.DataFrame):
    rows = [html.Tr([html.Th("Status"), html.Th("Status")])]
    for _, row in df.iterrows():
        rows.append(html.Tr([html.Td(row["status_name"]), html.Td(html.Span("", className=f"rag rag-{row['rag']}"))]))
    return html.Table(rows, className="compliance-table")


def render_dashboard():
    top_left = html.Div(
        [
            html.Div(
                [
                    html.Div(
                        [
                            html.Div("🇳🇿 AGRITECH SMART FARMING OPERATIONS DASHBOARD", className="header-title"),
                            html.Div("New Zealand Farm Intelligence Platform", className="header-sub"),
                        ],
                        className="header-left header-left-inline",
                    ),
                    html.Div(
                        [
                            html.Div("10:00 PM", className="header-time"),
                            html.Div("Mar 19", className="header-day"),
                            html.Div("Sep 20, 2022", className="header-date"),
                        ],
                        className="header-right header-right-inline",
                    ),
                ],
                className="dash-header",
            ),
            html.Section([kpi_card(row) for _, row in DATA["kpi"].head(16).iterrows()], className="kpi-grid"),
        ],
        className="top-left-block",
    )

    top_right = html.Div(
        [
            panel("Daily Milk production", graph("graph-milk-top", chart_milk(DATA["milk"]), 182), "graph-milk-top"),
            panel("Pasture Cover", graph("graph-pasture-top", chart_pasture(DATA["pasture"]), 182), "graph-pasture-top"),
            panel("Livestock weight gain", graph("graph-livestock-top", chart_livestock_weight(DATA["livestock_weight"]), 182), "graph-livestock-top"),
        ],
        className="top-right-block",
    )

    top_shell = html.Div([top_left, top_right], className="top-shell")

    upper_grid = html.Div(
        [
            html.Div(
                [
                    panel("Real-time IoT sensor network", graph("graph-sensors", chart_nz_map(DATA["sensors"]), 383), "graph-sensors", classes="cell-map"),
                    panel("Soil Moisture trend chart", graph("graph-soil-moisture", chart_soil_moisture(DATA["soil_moisture"]), 182), "graph-soil-moisture", classes="cell-soil"),
                    panel("NDVI vegetation health heatmap", graph("graph-ndvi", chart_ndvi(DATA["ndvi"]), 182), "graph-ndvi", classes="cell-ndvi"),
                ],
                className="upper-left-half",
            ),
            html.Div(
                [
                    panel("Pasture excavations", graph("graph-pasture-main", chart_pasture(DATA["pasture"]), 182), "graph-pasture-main", classes="cell-pasture"),
                    panel("Soil nutrient", graph("graph-soil-1", chart_soil_nutrients(DATA["soil_nutrients"]), 182), "graph-soil-1", classes="cell-soil-1"),
                    panel("Rainfall distribution", graph("graph-rainfall-a", chart_rainfall(DATA["rainfall"]), 182), "graph-rainfall-a", classes="cell-rain-a"),
                    panel("Soil nutrient", graph("graph-soil-2", chart_soil_nutrients(DATA["soil_nutrients"]), 182), "graph-soil-2", classes="cell-soil-2"),
                    panel("Rainfall distribution", graph("graph-rainfall-b", chart_rainfall(DATA["rainfall"]), 182), "graph-rainfall-b", classes="cell-rain-b"),
                    panel("Water usage efficiency", graph("graph-water-eff", chart_water_eff(DATA["water_eff"]), 182), "graph-water-eff", classes="cell-water"),
                ],
                className="upper-right-half",
            ),
        ],
        className="upper-analytics-grid",
    )

    row_c = html.Div(
        [
            html.Div(
                [
                    panel("Carbon emissions breakdown", graph("graph-carbon-category", chart_carbon_category(DATA["carbon"]), 141), "graph-carbon-category"),
                    panel("Carbon emissions breakdown", graph("graph-carbon-scope", chart_carbon_scope(DATA["carbon"]), 141), "graph-carbon-scope"),
                    panel("Pest and disease risk", graph("graph-pest", chart_pest(DATA["pest"]), 141), "graph-pest"),
                ],
                className="row-half",
            ),
            html.Div(
                [
                    panel("Farm revenue", graph("graph-revenue", chart_farm_revenue(DATA["revenue"]), 141), "graph-revenue"),
                    panel("Fertilizer application rate vs yield", graph("graph-fertilizer", chart_fertilizer(DATA["fertilizer"]), 141), "graph-fertilizer"),
                    panel("Export volume", graph("graph-exports", chart_exports(DATA["exports"]), 141), "graph-exports"),
                ],
                className="row-half",
            ),
        ],
        className="bottom-grid row-c",
    )

    row_d = html.Div(
        [
            panel("Weather station live", weather_table(DATA["weather"]), classes="table-panel"),
            panel("Feed conversion efficiency", graph("graph-feed", chart_feed_radar(DATA["feed"]), 141), "graph-feed"),
            panel("Paddock rotation", graph("graph-gantt", chart_paddock_gantt(DATA["gantt"]), 141), "graph-gantt"),
            panel("Livestock health events", graph("graph-health", chart_livestock_health(DATA["health"]), 141), "graph-health"),
            panel("Gross margin per enterprise", graph("graph-gross-margin", chart_gross_margin(DATA["gross_margin"]), 141), "graph-gross-margin"),
            panel("Compliance and sustainability scorecard", compliance_table(DATA["compliance"]), classes="table-panel"),
        ],
        className="bottom-grid row-d",
    )

    return [top_shell, upper_grid, row_c, row_d]


app.layout = html.Div(
    [html.Main(html.Div(render_dashboard(), className="dashboard-shell"), className="dash-main")],
    className="app-shell",
)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)
