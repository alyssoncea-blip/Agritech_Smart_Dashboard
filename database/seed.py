"""
seed.py — Gera o banco SQLite com dados mockados para o NZ Agritech Dashboard.
Execute: python database/seed.py
"""

import sqlite3, random, os
import numpy as np
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "agritech.db")
random.seed(42); np.random.seed(42)

MONTHS   = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
REGIONS  = ["Waikato","Canterbury","Southland","Hawkes Bay","Marlborough"]
PADDOCKS = [f"Paddock {i}" for i in range(1, 21)]
BREEDS   = ["Angus","Hereford","Friesian"]
ENTERPRISES = ["Dairy","Sheep","Beef","Deer","Cropping"]

def conn():
    return sqlite3.connect(DB_PATH)

def drop_create(cur, name, schema):
    cur.execute(f"DROP TABLE IF EXISTS {name}")
    cur.execute(f"CREATE TABLE {name} ({schema})")

def seed():
    c = conn(); cur = c.cursor()

    # ── KPI SUMMARY ───────────────────────────────────────────────────────────
    drop_create(cur, "kpi_summary",
        "metric TEXT PRIMARY KEY, value REAL, unit TEXT, icon TEXT")
    kpis = [
        ("Total Farm Area",              233.56, "hectares",    "🌿"),
        ("Active IoT Sensors Online",    210,    "online",      "📡"),
        ("Average Soil Moisture",        60.5,   "%",           "💧"),
        ("Average Soil Temperature",     23.0,   "°C",          "🌡"),
        ("Average NDVI",                 0.97,   "health index","🛰"),
        ("Total Livestock Headcount",    3330,   "head",        "🐄"),
        ("Daily Milk Production",        1175,   "liters",      "🥛"),
        ("Wool Yield",                   16.95,  "kg/animal",   "🐑"),
        ("Crop Yield",                   12.25,  "t/ha",        "🌾"),
        ("Water Usage",                  1.94,   "megalitres",  "🚿"),
        ("Carbon Footprint",             10.22,  "tCO2e",       "♻"),
        ("Fertilizer Application Rate",  16.7,   "kg DM/N20",   "🧪"),
        ("Pest & Disease Alert Count",   1,      "wm YTD",      "🐛"),
        ("Irrigation Efficiency",        10.0,   "%",           "💦"),
        ("Gross Farm Revenue",           75,     "M NZD",       "💰"),
        ("Cost of Production",           27.5,   "NZD/kgMS",    "📊"),
        ("Pasture Cover",                1850,   "kgDM/ha",     "🌱"),
        ("Evapotranspiration Rate",      4.2,    "mm/day",      "☁"),
        ("Rainfall YTD",                 680,    "mm",          "🌧"),
        ("Feed Conversion Ratio",        6.8,    "ratio",       "🌀"),
    ]
    cur.executemany("INSERT INTO kpi_summary VALUES (?,?,?,?)", kpis)

    # ── SOIL MOISTURE TREND (12 months x 6 zones) ────────────────────────────
    drop_create(cur, "soil_moisture",
        "month TEXT, zone TEXT, moisture REAL")
    rows = []
    for m in MONTHS:
        for z in ["Farm Zone A","Farm Zone B","Farm Zone C",
                  "Farm Zone D","Farm Zone E","Farm Zone F"]:
            base = 55 + random.uniform(-15, 20)
            rows.append((m, z, round(base, 1)))
    cur.executemany("INSERT INTO soil_moisture VALUES (?,?,?)", rows)

    # ── NDVI HEATMAP (25 weeks x 5 paddocks) ─────────────────────────────────
    drop_create(cur, "ndvi_heatmap",
        "week INTEGER, paddock TEXT, ndvi REAL")
    rows = []
    for w in range(1, 26):
        for p in ["Paddock A","Paddock B","Spaarland","Potasiu","Sulphur"]:
            rows.append((w, p, round(random.uniform(0.0, 1.0), 2)))
    cur.executemany("INSERT INTO ndvi_heatmap VALUES (?,?,?)", rows)

    # ── DAILY MILK PRODUCTION (365 days) ─────────────────────────────────────
    drop_create(cur, "milk_production",
        "day INTEGER, month TEXT, liters REAL")
    rows = []
    day = 1
    for mi, m in enumerate(MONTHS):
        days_in = 30
        for d in range(days_in):
            # Spring (Sep-Nov) and Autumn (Mar-Apr) flush
            seasonal = 1200 + 300 * np.sin((mi - 2) * np.pi / 6)
            val = max(200, seasonal + random.gauss(0, 80))
            rows.append((day, m, round(val, 0)))
            day += 1
    cur.executemany("INSERT INTO milk_production VALUES (?,?,?)", rows)

    # ── PASTURE COVER (wedge data) ────────────────────────────────────────────
    drop_create(cur, "pasture_cover",
        "rotation_day INTEGER, feed_demand REAL, feed_supply REAL")
    rows = []
    for d in range(1, 31):
        demand = 1600 + random.uniform(-100, 100)
        supply = 1700 + random.uniform(-200, 300)
        rows.append((d, round(demand,1), round(supply,1)))
    cur.executemany("INSERT INTO pasture_cover VALUES (?,?,?)", rows)

    # ── LIVESTOCK WEIGHT GAIN ─────────────────────────────────────────────────
    drop_create(cur, "livestock_weight",
        "time_weeks INTEGER, breed TEXT, weight_kg REAL")
    rows = []
    for t in range(0, 310, 10):
        for br in BREEDS:
            base = {"Angus":200,"Hereford":180,"Friesian":170}[br]
            gain = {"Angus":0.45,"Hereford":0.40,"Friesian":0.38}[br]
            w = base + gain * t + random.gauss(0, 8)
            rows.append((t, br, round(w,1)))
    cur.executemany("INSERT INTO livestock_weight VALUES (?,?,?)", rows)

    # ── RAINFALL (monthly, actual vs avg vs forecast) ─────────────────────────
    drop_create(cur, "rainfall",
        "month TEXT, actual REAL, long_term_avg REAL, niwa_forecast REAL")
    rows = []
    avg = [65,55,60,50,45,40,35,40,50,60,65,70]
    for i, m in enumerate(MONTHS):
        actual   = avg[i] + random.gauss(0, 10)
        forecast = avg[i] + random.gauss(0, 6)
        rows.append((m, round(actual,1), avg[i], round(forecast,1)))
    cur.executemany("INSERT INTO rainfall VALUES (?,?,?,?)", rows)

    # ── SOIL NUTRIENT HEATMAP ─────────────────────────────────────────────────
    drop_create(cur, "soil_nutrients",
        "paddock TEXT, nutrient TEXT, value REAL")
    rows = []
    nutrients = ["Nitrogen","Phosphorus","Potassium","Sulphur","pH"]
    for p in ["Paddock","Milk","Potasiu","Sulphur","pH"]:
        for n in nutrients:
            if n == "pH":
                val = round(random.uniform(5.5, 7.5), 1)
            else:
                val = round(random.uniform(10, 80), 1)
            rows.append((p, n, val))
    cur.executemany("INSERT INTO soil_nutrients VALUES (?,?,?)", rows)

    # ── WATER USAGE EFFICIENCY (24 months) ───────────────────────────────────
    drop_create(cur, "water_efficiency",
        "month INTEGER, irrigation_vol REAL, crop_output_ratio REAL")
    rows = []
    for i in range(1, 25):
        iv = random.uniform(200, 1000)
        cr = random.uniform(0.3, 1.0)
        rows.append((i, round(iv,1), round(cr,2)))
    cur.executemany("INSERT INTO water_efficiency VALUES (?,?,?)", rows)

    # ── CARBON EMISSIONS ─────────────────────────────────────────────────────
    drop_create(cur, "carbon_emissions",
        "scope TEXT, category TEXT, value REAL")
    rows = [
        ("Scope 1","Livestock",          45.0),
        ("Scope 1","Enteric Fermentation",30.0),
        ("Scope 1","Effluent",           12.0),
        ("Scope 1","Fertilizer",         10.0),
        ("Scope 2","Fuel",                8.0),
        ("Scope 2","Electricity",         5.0),
        ("Scope 3","Other",               3.0),
    ]
    cur.executemany("INSERT INTO carbon_emissions VALUES (?,?,?)", rows)

    # ── PEST & DISEASE RISK HEATMAP ──────────────────────────────────────────
    drop_create(cur, "pest_risk",
        "pest TEXT, season TEXT, risk_level REAL")
    pests   = ["Botrytis","Phytophthora","Fusarium","Armyworm","Clover root weevil"]
    seasons = ["Season","Month","Mar","Non"]
    rows = []
    for p in pests:
        for s in seasons:
            rows.append((p, s, round(random.uniform(0.0, 1.0), 2)))
    cur.executemany("INSERT INTO pest_risk VALUES (?,?,?)", rows)

    # ── FARM REVENUE WATERFALL ────────────────────────────────────────────────
    drop_create(cur, "farm_revenue",
        "label TEXT, value REAL, measure TEXT")
    rows = [
        ("Milk revenue",    1200, "absolute"),
        ("Wool revenue",     420, "relative"),
        ("Meat revenue",     300, "relative"),
        ("Crop revenue",     180, "relative"),
        ("Less input costs",-200, "relative"),
        ("Freight/process", -502, "relative"),
        ("Levies",          -193, "relative"),
        ("Net farm income",    0, "total"),
    ]
    cur.executemany("INSERT INTO farm_revenue VALUES (?,?,?)", rows)

    # ── FERTILIZER VS YIELD SCATTER ───────────────────────────────────────────
    drop_create(cur, "fertilizer_yield",
        "application_rate REAL, yield_response REAL")
    rows = []
    for _ in range(60):
        rate = random.uniform(0, 200)
        yield_r = 800 + 4*rate - 0.015*(rate**2) + random.gauss(0,60)
        rows.append((round(rate,1), round(yield_r,1)))
    cur.executemany("INSERT INTO fertilizer_yield VALUES (?,?)", rows)

    # ── EXPORT VOLUME ─────────────────────────────────────────────────────────
    drop_create(cur, "export_volume",
        "commodity TEXT, volume_kt REAL")
    rows = [
        ("Dairy",     38), ("Beef", 32), ("Lamb", 28),
        ("Kiwifruit",  6), ("Wine",  5), ("Timber", 3), ("Seafood", 2),
    ]
    cur.executemany("INSERT INTO export_volume VALUES (?,?)", rows)

    # ── WEATHER STATIONS ─────────────────────────────────────────────────────
    drop_create(cur, "weather_stations",
        "station TEXT, wind_speed REAL, temp REAL, dew REAL, uv_index REAL")
    data = [
        ("Station 1", -8, 15, 5,   0),
        ("Station 2",  3,  25, 20, 135),
        ("Station 3", 17, 25, 37, 120),
        ("Station 4", 17, 25, 66,  83),
        ("Station 5",  0, 25,  5,   0),
    ]
    cur.executemany("INSERT INTO weather_stations VALUES (?,?,?,?,?)", data)

    # ── FEED CONVERSION RADAR ─────────────────────────────────────────────────
    drop_create(cur, "feed_conversion",
        "enterprise TEXT, dimension TEXT, score REAL")
    rows = []
    dims = ["FCR","Intake","Output","Efficiency","Margin"]
    for e in ENTERPRISES:
        for d in dims:
            rows.append((e, d, round(random.uniform(40, 95), 1)))
    cur.executemany("INSERT INTO feed_conversion VALUES (?,?,?)", rows)

    # ── PADDOCK ROTATION GANTT ────────────────────────────────────────────────
    drop_create(cur, "paddock_rotation",
        "paddock TEXT, start_day INTEGER, end_day INTEGER, activity TEXT")
    rows = []
    for i, p in enumerate(PADDOCKS):
        start = random.randint(0, 60)
        graze_end = start + random.randint(5, 15)
        rest_end  = graze_end + random.randint(10, 25)
        n_app     = rest_end + random.randint(2, 8)
        rows += [
            (p, start,     graze_end, "Grazing interval"),
            (p, graze_end, rest_end,  "Rest period"),
            (p, rest_end,  n_app,     "Nitrogen application"),
        ]
    cur.executemany("INSERT INTO paddock_rotation VALUES (?,?,?,?)", rows)

    # ── LIVESTOCK HEALTH EVENTS ───────────────────────────────────────────────
    drop_create(cur, "livestock_health",
        "event TEXT, mob TEXT, per_wab REAL, drenching REAL")
    rows = [
        ("Vaccination",        "Mob A", 0.5, 1.0),
        ("Drenching",          "Mob B", 2.0, 4.0),
        ("Pregnancy Scanning", "Mob C", 2.5, 0.0),
        ("Scanning",           "Mob D", 3.0, 0.5),
        ("Weaning",            "Mob E", 4.5, 1.5),
    ]
    cur.executemany("INSERT INTO livestock_health VALUES (?,?,?,?)", rows)

    # ── GROSS MARGIN PER ENTERPRISE ───────────────────────────────────────────
    drop_create(cur, "gross_margin",
        "enterprise TEXT, category TEXT, value REAL")
    cats = ["Dairy","Sheep","Beef","Cropping"]
    for e in ENTERPRISES:
        for cat in cats:
            rows_gm = round(random.uniform(300, 2800), 0)
    rows = []
    for e in ENTERPRISES:
        for cat in cats:
            rows.append((e, cat, round(random.uniform(300, 2800), 0)))
    cur.executemany("INSERT INTO gross_margin VALUES (?,?,?)", rows)

    # ── COMPLIANCE SCORECARD ──────────────────────────────────────────────────
    drop_create(cur, "compliance",
        "status_name TEXT, rag TEXT")
    rows = [
        ("He Waka Eke Noa emissions reporting status", "R"),
        ("Freshwater Farm Plan compliance status",     "A"),
        ("Good Agricultural Practice GAP certification","A"),
        ("Water take consent status",                  "R"),
        ("ETS carbon credit balance",                  "A"),
    ]
    cur.executemany("INSERT INTO compliance VALUES (?,?)", rows)

    # ── NZ MAP SENSOR LOCATIONS ───────────────────────────────────────────────
    drop_create(cur, "sensor_locations",
        "region TEXT, lat REAL, lon REAL, status TEXT, sensor_type TEXT")
    sensors = [
        ("Waikato",    -37.78, 175.28, "green",  "Soil Moisture"),
        ("Waikato",    -37.90, 175.50, "green",  "Temperature"),
        ("Hawkes Bay", -39.65, 176.87, "yellow", "Rainfall"),
        ("Hawkes Bay", -39.80, 176.50, "green",  "Wind"),
        ("Marlborough",-41.51, 173.96, "green",  "Soil Moisture"),
        ("Marlborough",-41.70, 174.00, "red",    "Temperature"),
        ("Canterbury", -43.53, 172.63, "green",  "Soil Moisture"),
        ("Canterbury", -43.80, 171.50, "yellow", "Rainfall"),
        ("Canterbury", -44.00, 170.50, "green",  "Wind"),
        ("Southland",  -45.87, 168.35, "green",  "Temperature"),
        ("Southland",  -46.10, 168.00, "red",    "Rainfall"),
        ("Southland",  -45.50, 167.80, "green",  "Soil Moisture"),
    ]
    cur.executemany("INSERT INTO sensor_locations VALUES (?,?,?,?,?)", sensors)

    c.commit(); c.close()
    print(f"Banco criado em: {DB_PATH}")

if __name__ == "__main__":
    seed()
