# app.py — Climate Temperature Tracker
# ======================================
# Flask is a "micro web framework" for Python.
# It maps URL paths to Python functions (called "routes" or "views").

import sqlite3                      # Built-in Python library for SQLite databases
import json                         # Built-in library to convert Python dicts → JSON strings
from flask import Flask, render_template, request, redirect, url_for

# ------------------------------------------------------------------
# App Setup
# ------------------------------------------------------------------

# Flask(__name__) creates our app.
# __name__ tells Flask where to look for templates and static files
# relative to THIS file's location.
app = Flask(__name__)

# The path to our SQLite database file.
# SQLite stores everything in a single .db file — no server needed!
DATABASE = "climate.db"


# ------------------------------------------------------------------
# Database Helper
# ------------------------------------------------------------------

def get_db_connection():
    """
    Opens a connection to the SQLite database.

    sqlite3.connect() opens (or creates) the .db file.
    row_factory = sqlite3.Row makes rows behave like dicts,
    so we can access columns by name: row["city"] instead of row[0].
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Reads schema.sql and executes it against the database.
    Called once at startup to create the table if it doesn't exist.

    open() reads the file as a string.
    conn.executescript() runs multiple SQL statements at once.
    """
    with open("schema.sql", "r") as f:
        schema = f.read()
    conn = get_db_connection()
    conn.executescript(schema)
    conn.commit()   # commit() saves changes permanently
    conn.close()


# ------------------------------------------------------------------
# Routes
# ------------------------------------------------------------------

# @app.route("/") is a decorator that tells Flask:
# "When someone visits the root URL, call the index() function."

@app.route("/", methods=["GET"])
def index():
    """
    GET /  — Display all readings + the chart.

    Steps:
    1. Open a DB connection
    2. SELECT all rows, ordered by date (oldest → newest for the chart)
    3. Pass the data to our HTML template
    """
    conn = get_db_connection()

    # fetchall() returns a list of Row objects.
    # ORDER BY date ASC keeps the chart's x-axis in chronological order.
    readings = conn.execute(
        "SELECT id, city, temperature, date FROM readings ORDER BY date ASC"
    ).fetchall()

    conn.close()

    # --- Build chart data for Chart.js ---
    # Chart.js needs labels (x-axis) and datasets (lines).
    # We want one line per city, so we group readings by city name.

    # First, collect all unique city names while preserving order
    cities_seen = []
    for r in readings:
        if r["city"] not in cities_seen:
            cities_seen.append(r["city"])

    # Collect all unique dates (x-axis labels)
    dates_seen = []
    for r in readings:
        if r["date"] not in dates_seen:
            dates_seen.append(r["date"])

    # Build a dataset dict per city: { city_name: [temp_or_None, ...] }
    # We use None for missing dates so Chart.js can span gaps properly.
    city_data = {city: [None] * len(dates_seen) for city in cities_seen}
    for r in readings:
        date_index = dates_seen.index(r["date"])
        city_data[r["city"]][date_index] = r["temperature"]

    # Pretty colors for each city line on the chart
    palette = ["#38bdf8", "#fb923c", "#4ade80", "#f472b6", "#a78bfa"]

    datasets = []
    for i, city in enumerate(cities_seen):
        datasets.append({
            "label": city,
            "data": city_data[city],
            # None values become null in JSON — Chart.js skips them
            "borderColor": palette[i % len(palette)],
            "backgroundColor": palette[i % len(palette)] + "33",  # 20% opacity fill
            "tension": 0.3,         # Smooth curve (0 = straight lines)
            "fill": True,
            "spanGaps": True,       # Draw a line over missing dates
            "pointRadius": 5,
        })

    # json.dumps() converts Python dicts/lists into a JSON string
    # that we can safely embed inside a <script> tag in HTML.
    chart_labels = json.dumps(dates_seen)
    chart_datasets = json.dumps(datasets)

    # render_template() finds templates/index.html and fills in
    # the variables we pass as keyword arguments.
    return render_template(
        "index.html",
        readings=readings,           # list of Row objects → used in the table
        chart_labels=chart_labels,   # JSON string → used by Chart.js
        chart_datasets=chart_datasets,
    )


@app.route("/add", methods=["POST"])
def add_reading():
    """
    POST /add  — Save a new temperature reading.

    When an HTML form with method="POST" action="/add" is submitted,
    Flask populates request.form with the field values.

    Steps:
    1. Read the form fields
    2. Basic validation
    3. INSERT a new row into the database
    4. Redirect back to the home page (PRG pattern*)

    *PRG = Post / Redirect / Get.
    After a POST we always redirect so that refreshing the page
    doesn't accidentally re-submit the form.
    """
    # request.form is a dict-like object. .get() returns None if missing.
    city        = request.form.get("city", "").strip()
    temperature = request.form.get("temperature", "").strip()
    date        = request.form.get("date", "").strip()

    # Simple server-side validation — never trust the client alone!
    if not city or not temperature or not date:
        # In a real app you'd flash an error message; here we just redirect.
        return redirect(url_for("index"))

    # Convert temperature from string → float so SQLite stores it as REAL
    try:
        temperature = float(temperature)
    except ValueError:
        return redirect(url_for("index"))

    conn = get_db_connection()

    # Parameterised query: the ? placeholders are filled safely by sqlite3.
    # NEVER use f-strings or string concatenation for SQL — that causes
    # SQL injection vulnerabilities!
    conn.execute(
        "INSERT INTO readings (city, temperature, date) VALUES (?, ?, ?)",
        (city, temperature, date),
    )

    conn.commit()   # Save the new row to disk
    conn.close()

    # url_for("index") generates the URL for our index() function → "/"
    return redirect(url_for("index"))


# ------------------------------------------------------------------
# Entry Point
# ------------------------------------------------------------------

# This block only runs when you execute `python app.py` directly.
# It is skipped when a production server (like gunicorn) imports the module.
if __name__ == "__main__":
    print("Initialising database …")
    init_db()                           # Create table + seed data
    print("Starting Flask dev server …")
    app.run(debug=True)                 # debug=True auto-reloads on file save
