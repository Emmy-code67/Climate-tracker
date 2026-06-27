-- schema.sql
-- This file defines the structure of our SQLite database.
-- Run this once to create the table before starting the Flask app.
-- In SQLite, you can run this with: sqlite3 climate.db < schema.sql

-- DROP TABLE IF EXISTS lets us re-run this file cleanly during development
-- without getting "table already exists" errors.
DROP TABLE IF EXISTS readings;

-- CREATE TABLE defines the columns (fields) for our readings table.
CREATE TABLE readings (
    -- INTEGER PRIMARY KEY tells SQLite to auto-increment this ID
    -- every time a new row is inserted. We never have to set it ourselves.
    id          INTEGER PRIMARY KEY AUTOINCREMENT,

    -- TEXT stores strings like city names.
    -- NOT NULL means this field is required — SQLite will reject a row without it.
    city        TEXT NOT NULL,

    -- REAL stores decimal numbers (e.g. 23.5 degrees).
    temperature REAL NOT NULL,

    -- We store the date as TEXT in ISO 8601 format: "YYYY-MM-DD"
    -- This format sorts correctly alphabetically, which matters for our chart.
    date        TEXT NOT NULL
);

-- Optionally seed some sample data so the chart isn't empty on first run.
-- The strftime('%Y-%m-%d', 'now', ...) expressions generate relative dates.
INSERT INTO readings (city, temperature, date) VALUES
    ('Accra',  28.5, strftime('%Y-%m-%d', 'now', '-6 days')),
    ('Accra',  29.1, strftime('%Y-%m-%d', 'now', '-5 days')),
    ('Accra',  27.8, strftime('%Y-%m-%d', 'now', '-4 days')),
    ('Kumasi', 26.3, strftime('%Y-%m-%d', 'now', '-4 days')),
    ('Accra',  30.2, strftime('%Y-%m-%d', 'now', '-3 days')),
    ('Kumasi', 25.9, strftime('%Y-%m-%d', 'now', '-3 days')),
    ('Accra',  31.0, strftime('%Y-%m-%d', 'now', '-2 days')),
    ('Kumasi', 27.4, strftime('%Y-%m-%d', 'now', '-2 days')),
    ('Accra',  29.6, strftime('%Y-%m-%d', 'now', '-1 days')),
    ('Kumasi', 26.8, strftime('%Y-%m-%d', 'now', '-1 days'));
