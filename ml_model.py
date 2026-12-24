import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression
import joblib
import os

DB_NAME = "expenses.db"
MODEL_FILE = "expense_model.pkl"

def get_monthly_data():
    conn = sqlite3.connect(DB_NAME)
    query = """
        SELECT strftime('%Y-%m', date) as month, SUM(amount) as total
        FROM expenses
        WHERE type='Expense'
        GROUP BY month
        ORDER BY month
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def train_model():
    df = get_monthly_data()
    if len(df) < 2:
        return None, "Need at least 2 months data for prediction."
    df['month_num'] = range(1, len(df)+1)
    X = df[['month_num']]
    y = df['total']
    model = LinearRegression()
    model.fit(X, y)
    joblib.dump(model, MODEL_FILE)
    return model, f"Model trained on {len(df)} months data!"

def predict_next_month():
    df = get_monthly_data()
    if len(df) < 2:
        return None, "Add expenses for at least 2 different months to predict."
    model, msg = train_model()
    if model is None:
        return None, msg
    next_month_num = len(df) + 1
    prediction = model.predict([[next_month_num]])[0]
    return round(prediction, 2), f"Based on {len(df)} months trend"

if __name__ == "__main__":
    print(get_monthly_data())
    pred, msg = predict_next_month()
    print(msg)
    print(f"Predicted Next Month: Rs.{pred}")