import sqlite3

DB_NAME = "expenses.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT,
            type TEXT NOT NULL DEFAULT 'Expense'
        )
    ''')
    conn.commit()
    conn.close()
    print("Database created successfully!")

def add_expense(date, category, amount, note, type="Expense"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO expenses (date, category, amount, note, type)
        VALUES (?, ?, ?, ?, ?)
    ''', (date, category, amount, note, type))
    conn.commit()
    conn.close()
    return True

def get_all_expenses():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_expense(id, date, category, amount, note):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE expenses 
        SET date=?, category=?, amount=?, note=?
        WHERE id=?
    ''', (date, category, amount, note, id))
    conn.commit()
    conn.close()
    return True

def delete_expense(id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return True

def get_total_spent():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) as total FROM expenses WHERE type='Expense'")
    result = cursor.fetchone()
    conn.close()
    return result['total'] if result['total'] else 0

if __name__ == "__main__":
    init_db()