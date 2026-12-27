import re, sqlite3
from contextlib import closing
from pathlib import Path
from flask import Flask, jsonify, request

app = Flask(__name__, static_folder="docs")
DB = Path(__file__).with_name("budget.db")
SCHEMA = """
CREATE TABLE IF NOT EXISTS months(month TEXT PRIMARY KEY, income REAL NOT NULL);
CREATE TABLE IF NOT EXISTS categories(month TEXT, id TEXT, name TEXT, type TEXT, plan REAL,
  PRIMARY KEY(month, id));
CREATE TABLE IF NOT EXISTS expenses(month TEXT, id TEXT, cat TEXT, amt REAL, note TEXT, date TEXT,
  PRIMARY KEY(month, id));
"""

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con

def rows(con, sql, *args):
    return [dict(r) for r in con.execute(sql, args)]

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.get("/api/months/<month>")
def get_month(month):
    with closing(connect()) as con:
        m = con.execute("SELECT income FROM months WHERE month=?", (month,)).fetchone()
        if not m:
            return jsonify(None)
        return jsonify(
            income=m["income"],
            cats=rows(con, "SELECT id,name,type,plan FROM categories WHERE month=? ORDER BY rowid", month),
            spend=rows(con, "SELECT id,cat,amt,note,date FROM expenses WHERE month=? ORDER BY rowid", month))

@app.put("/api/months/<month>")
def put_month(month):
    d = request.get_json(silent=True)
    if not re.fullmatch(r"\d{4}-\d{2}", month) or not d:
        return jsonify(error="Invalid data"), 400
    try:
        with closing(connect()) as con, con:  # one transaction: all or nothing
            con.execute("INSERT OR REPLACE INTO months VALUES(?,?)", (month, float(d["income"])))
            con.execute("DELETE FROM categories WHERE month=?", (month,))
            con.execute("DELETE FROM expenses WHERE month=?", (month,))
            con.executemany("INSERT INTO categories VALUES(?,?,?,?,?)",
                [(month, c["id"], c["name"], c["type"], float(c["plan"])) for c in d["cats"]])
            con.executemany("INSERT INTO expenses VALUES(?,?,?,?,?,?)",
                [(month, s["id"], s["cat"], float(s["amt"]), s["note"], s["date"]) for s in d["spend"]])
    except (KeyError, TypeError, ValueError, sqlite3.Error):
        return jsonify(error="Invalid data"), 400
    return jsonify(ok=True)

@app.get("/api/all")
def all_data():
    with closing(connect()) as con:
        return jsonify(
            months=rows(con, """SELECT month, income,
              (SELECT COALESCE(SUM(plan),0) FROM categories c WHERE c.month=m.month) planned,
              (SELECT COALESCE(SUM(amt),0) FROM expenses e WHERE e.month=m.month) spent
              FROM months m ORDER BY month DESC"""),
            expenses=rows(con, """SELECT e.date, c.name category, e.note, e.amt FROM expenses e
              LEFT JOIN categories c ON c.month=e.month AND c.id=e.cat ORDER BY e.date DESC"""))

if __name__ == "__main__":
    app.run(port=5000)
