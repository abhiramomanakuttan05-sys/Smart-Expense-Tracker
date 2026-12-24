import sqlite3

DB_NAME = "expenses.db"

def init_budget_table():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            budget REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def set_budget(month, amount):
    init_budget_table()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO budgets (month, budget) VALUES (?,?)", (month, amount))
    conn.commit()
    conn.close()

def get_budget(month):
    init_budget_table()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT budget FROM budgets WHERE month=?", (month,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None

def get_month_spent(month):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT SUM(amount) FROM expenses WHERE strftime('%Y-%m', date)=? AND type='Expense'", (month,))
    row = c.fetchone()
    conn.close()
    return row[0] if row[0] else 0

def get_budget_status(month):
    budget = get_budget(month)
    if budget is None:
        return None
    spent = get_month_spent(month)
    remaining = budget - spent
    percent = (spent / budget * 100) if budget > 0 else 0
    return budget, spent, remaining, percent