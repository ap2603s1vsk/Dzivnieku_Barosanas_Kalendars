import sqlite3

db = sqlite3.connect("database.db")
cur = db.cursor()

# Izveido tabulu dzīvniekiem
cur.execute("""
CREATE TABLE IF NOT EXISTS pets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    food TEXT,
    times INTEGER,
    theme TEXT,
    color TEXT
)
""")

# Izveido barošanas ierakstu tabulu
cur.execute("""
CREATE TABLE IF NOT EXISTS feeding_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pet_id INTEGER,
    day TEXT,
    feed_number INTEGER,
    is_done INTEGER DEFAULT 0  -- 0 = nav pabarots, 1 = pabarots
)
""")

db.commit()
db.close()
print("Datubāze gatava")
