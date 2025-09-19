import sqlite3

DB_NAME = "planner.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )""")

        c.execute("""
        CREATE TABLE IF NOT EXISTS plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            calories_burned INTEGER,
            duration INTEGER,
            status TEXT DEFAULT 'Planned',
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")

        c.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            user_id INTEGER PRIMARY KEY,
            name TEXT, 
            age INTEGER, 
            height REAL, 
            weight REAL,
            goal TEXT, 
            goal_calories INTEGER DEFAULT 500,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")


def create_user(username, password):
    try:
        with sqlite3.connect(DB_NAME) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            return True
    except sqlite3.IntegrityError:
        return False


def authenticate_user(username, password):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE username = ? AND password = ?", (username, password))
        user = c.fetchone()
        return user[0] if user else None


def add_plan(user_id, date, type_, category, desc, cal, dur, status="Planned"):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO plans (user_id, date, type, category, description, calories_burned, duration, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, date, type_, category, desc, cal, dur, status))
        return c.lastrowid


def get_user_plans(user_id):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM plans WHERE user_id = ?", (user_id,))
        return c.fetchall()


def update_plan_status(plan_id, status):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("UPDATE plans SET status = ? WHERE id = ?", (status, plan_id))


def delete_plan(plan_id):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM plans WHERE id = ?", (plan_id,))


def get_weekly_summary(user_id):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("""
            SELECT date, SUM(calories_burned), SUM(duration)
            FROM plans
            WHERE user_id = ? AND status = 'Completed'
            GROUP BY date ORDER BY date DESC LIMIT 7
        """, (user_id,))
        return c.fetchall()


def create_user_profile(user_id, name, age, height, weight, goal, goal_calories):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO profiles (user_id, name, age, height, weight, goal, goal_calories)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, name, age, height, weight, goal, goal_calories))


def get_user_profile(user_id):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,))
        return c.fetchone()
