import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
from database import init_db, add_expense, get_all_expenses, delete_expense
from categorize import auto_categorize, get_all_categories
from ml_model import predict_next_month, get_monthly_data
from budget import set_budget, get_budget_status

st.set_page_config(page_title="Smart Expense Tracker", page_icon="💰", layout="wide")
init_db()

st.title("💰 Smart Expense Tracker")
st.write("Track, Categorize & Predict Your Spending with ML")

# Sidebar - Add Expense
st.sidebar.header("➕ Add New Expense")
with st.sidebar.form("add_form"):
    exp_date = st.date_input("Date", date.today())
    amount = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
    note = st.text_input("What did you spend on?", placeholder="e.g. Swiggy lunch")
    exp_type = st.selectbox("Type", ["Expense", "Income"])
    submit = st.form_submit_button("Add Expense")
    if submit:
        if note.strip() == "":
            st.sidebar.error("Please enter what you spent on!")
        else:
            category = auto_categorize(note)
            if exp_type == "Income":
                category = "Income"
            add_expense(str(exp_date), category, amount, note, exp_type)
            st.sidebar.success(f"Added ₹{amount} as {category}!")
            st.rerun()

# Sidebar - Budget
st.sidebar.markdown("---")
st.sidebar.header("🎯 Monthly Budget")
current_month_str = date.today().strftime("%Y-%m")
budget_input = st.sidebar.number_input("Set Budget for This Month (₹)", min_value=0.0, step=500.0)
if st.sidebar.button("Save Budget"):
    set_budget(current_month_str, budget_input)
    st.sidebar.success(f"Budget set: ₹{budget_input:,.0f}")
    st.rerun()

# Load Data
rows = get_all_expenses()
if rows:
    df = pd.DataFrame([dict(r) for r in rows])
    df['date'] = pd.to_datetime(df['date'])
    df_exp = df[df['type'] == 'Expense']
else:
    df = pd.DataFrame()
    df_exp = pd.DataFrame()

if not df_exp.empty:
    total = df_exp['amount'].sum()
    this_month = df_exp[df_exp['date'].dt.month == date.today().month]['amount'].sum()
    today_spent = df_exp[df_exp['date'].dt.date == date.today()]['amount'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💸 Total Spent", f"₹{total:,.0f}")
    col2.metric("📅 This Month", f"₹{this_month:,.0f}")
    col3.metric("📆 Today", f"₹{today_spent:,.0f}")
    col4.metric("🧾 Total Entries", len(df_exp))

    # Budget Alert
    st.subheader("🎯 Budget Alert")
    status = get_budget_status(current_month_str)
    if status:
        budget_amt, spent_amt, remaining, percent = status
        st.write(f"Budget: ₹{budget_amt:,.0f} | Spent: ₹{spent_amt:,.0f} | Remaining: ₹{remaining:,.0f}")
        st.progress(min(percent/100, 1.0))
        if percent >= 100:
            st.error(f"🚨 Budget Exceeded! You overspent by ₹{-remaining:,.0f}")
        elif percent >= 80:
            st.warning(f"⚠️ Warning! You used {percent:.0f}% of your budget. Spend carefully!")
        elif percent >= 50:
            st.info(f"You used {percent:.0f}% of your budget.")
        else:
            st.success(f"Good! You used only {percent:.0f}% of your budget.")
    else:
        st.info("Set a monthly budget from the left sidebar to track it here.")

    # AI Prediction
    st.subheader("🤖 AI Prediction")
    pred, msg = predict_next_month()
    if pred:
        st.success(f"**Predicted Next Month Spend: ₹{pred:,.0f}** - {msg}")
    else:
        st.warning("Add expenses for at least 2 different months to get ML prediction.")

    # Charts
    st.subheader("📊 Spending Analysis")
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.write("**By Category**")
        cat_sum = df_exp.groupby('category')['amount'].sum()
        fig1, ax1 = plt.subplots()
        ax1.pie(cat_sum, labels=cat_sum.index, autopct='%1.1f%%', startangle=90)
        ax1.axis('equal')
        st.pyplot(fig1)
    with chart_col2:
        st.write("**Month-wise Trend**")
        monthly = get_monthly_data()
        if not monthly.empty:
            st.bar_chart(monthly.set_index('month')['total'])

    # All Expenses Table
    st.subheader("📋 All Expenses")
    filter_cat = st.selectbox("Filter by Category", ["All"] + get_all_categories())
    if filter_cat != "All":
        df_show = df[df['category'] == filter_cat]
    else:
        df_show = df
    st.dataframe(df_show[['date', 'category', 'amount', 'note', 'type']].sort_values('date', ascending=False), use_container_width=True)

    # Delete
    st.subheader("🗑️ Delete Expense")
    id_to_delete = st.selectbox("Select ID to delete", df['id'].tolist())
    if st.button("Delete Selected"):
        delete_expense(id_to_delete)
        st.success("Deleted!")
        st.rerun()

    # Download Report
    st.subheader("📥 Download Report")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(label="Download Full Report as CSV", data=csv, file_name=f"expense_report_{date.today()}.csv", mime="text/csv")

    # Monthly Summary
    st.subheader("📄 Monthly Summary")
    monthly_summary = df_exp.groupby(df_exp['date'].dt.to_period('M'))['amount'].sum().reset_index()
    monthly_summary['date'] = monthly_summary['date'].astype(str)
    st.table(monthly_summary)

else:
    st.info("👋 No expenses yet! Add your first expense from the left sidebar.")

st.markdown("---")
st.caption("Built with Python | SQLite | Scikit-learn | Streamlit - BCA Final Year Project")