import sqlite3
from assessment import analyze_score

def generate_dev_plan(user_id, score):
    recommendation = analyze_score(score)
    conn = sqlite3.connect("database/db.sqlite3")
    c = conn.cursor()
    c.execute("INSERT INTO DevelopmentPlan (user_id, recommendations) VALUES (?, ?)",
              (user_id, recommendation))
    conn.commit()
    conn.close()
    return recommendation
