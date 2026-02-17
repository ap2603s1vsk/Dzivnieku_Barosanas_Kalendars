from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)


DAYS = ["Pirmdiena", "Otrdiena", "Trešdiena",
        "Ceturtdiena", "Piektdiena", "Sestdiena", "Svētdiena"]

def get_db():
    return sqlite3.connect("database.db")


# Galvenā lapa
@app.route("/")
def index():
    db = get_db()
    cur = db.cursor()

    # Nosaka šodienas dienu
    today_index = datetime.now().weekday()
    today_day = DAYS[today_index]
    today_date = datetime.now().strftime("%d.%m.%Y")

    # Iegūst visus barošanas ierakstus ar dzīvnieku informāciju
    cur.execute("""
        SELECT pets.id, pets.name, pets.food, pets.theme,
               feeding_log.id, feeding_log.day,
               feeding_log.feed_number, feeding_log.is_done
        FROM feeding_log
        JOIN pets ON pets.id = feeding_log.pet_id
        ORDER BY feeding_log.day, pets.name, feeding_log.feed_number
    """)

    data = cur.fetchall()

    # Iegūst šodienas kopsavilkumu, to kas atrodas galvenās lapas galvenē
    cur.execute("""
        SELECT pets.name,
               SUM(feeding_log.is_done),
               COUNT(feeding_log.id),
               pets.theme
        FROM feeding_log
        JOIN pets ON pets.id = feeding_log.pet_id
        WHERE feeding_log.day = ?
        GROUP BY pets.name
    """, (today_day,))
    summary_today = cur.fetchall()

    db.close()

    # Nosūta datus uz HTML lapu
    return render_template(
        "index.html",
        data=data,
        days=DAYS,
        summary=summary_today,
        today_day=today_day,
        today_date=today_date,
    )


# Dzīvnieka pievienošana
@app.route("/add", methods=["GET", "POST"])
def add_pet():
    if request.method == "POST":
        name = request.form["name"]
        food = request.form["food"]
        times = int(request.form["times"])
        theme = request.form["theme"]
        selected_days = request.form.getlist("days")

        db = get_db()
        cur = db.cursor()

        cur.execute(
            "INSERT INTO pets (name, food, times, theme) VALUES (?, ?, ?, ?)",
            (name, food, times, theme)
        )
        pet_id = cur.lastrowid

        # Izveido barošanas ierakstus katrai izvēlētajai dienai
        for day in selected_days:
            for i in range(1, times + 1):
                cur.execute(
                    "INSERT INTO feeding_log (pet_id, day, feed_number) VALUES (?, ?, ?)",
                    (pet_id, day, i)
                )

        db.commit()
        db.close()
        return redirect(url_for("index"))

    return render_template("add_pet.html", days=DAYS)


# Atzīmē barošanu kā pabeigtu
@app.route("/feed/<int:log_id>")
def feed(log_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("UPDATE feeding_log SET is_done = 1 WHERE id = ?", (log_id,))
    db.commit()
    db.close()
    return redirect(url_for("index"))


# Dzēš konkrētu barošanas ierakstu
@app.route("/delete/<int:log_id>")
def delete_log(log_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM feeding_log WHERE id = ?", (log_id,))
    db.commit()
    db.close()
    return redirect(url_for("index"))


# Notīra visu kalendāru
@app.route("/reset_calendar", methods=["POST"])
def reset_calendar():
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM feeding_log")
    db.commit()
    db.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
