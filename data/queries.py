"""
queries.py — Camada de dados: SQLite → Pandas DataFrames.
"""
import sqlite3, os, pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "agritech.db")

def _c(): return sqlite3.connect(DB_PATH)

def get_kpis():             return pd.read_sql("SELECT * FROM kpi_summary", _c())
def get_soil_moisture():    return pd.read_sql("SELECT * FROM soil_moisture", _c())
def get_ndvi():             return pd.read_sql("SELECT * FROM ndvi_heatmap ORDER BY week", _c())
def get_milk():             return pd.read_sql("SELECT * FROM milk_production ORDER BY day", _c())
def get_pasture():          return pd.read_sql("SELECT * FROM pasture_cover", _c())
def get_livestock_weight(): return pd.read_sql("SELECT * FROM livestock_weight", _c())
def get_rainfall():         return pd.read_sql("SELECT * FROM rainfall", _c())
def get_soil_nutrients():   return pd.read_sql("SELECT * FROM soil_nutrients", _c())
def get_water_eff():        return pd.read_sql("SELECT * FROM water_efficiency ORDER BY month", _c())
def get_carbon():           return pd.read_sql("SELECT * FROM carbon_emissions", _c())
def get_pest():             return pd.read_sql("SELECT * FROM pest_risk", _c())
def get_farm_revenue():     return pd.read_sql("SELECT * FROM farm_revenue", _c())
def get_fertilizer():       return pd.read_sql("SELECT * FROM fertilizer_yield", _c())
def get_exports():          return pd.read_sql("SELECT * FROM export_volume ORDER BY volume_kt DESC", _c())
def get_weather():          return pd.read_sql("SELECT * FROM weather_stations", _c())
def get_feed_conv():        return pd.read_sql("SELECT * FROM feed_conversion", _c())
def get_paddock_rotation(): return pd.read_sql("SELECT * FROM paddock_rotation", _c())
def get_livestock_health(): return pd.read_sql("SELECT * FROM livestock_health", _c())
def get_gross_margin():     return pd.read_sql("SELECT * FROM gross_margin", _c())
def get_compliance():       return pd.read_sql("SELECT * FROM compliance", _c())
def get_sensors():          return pd.read_sql("SELECT * FROM sensor_locations", _c())
