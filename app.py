import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent / "banksight.db"

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

# Page config
st.set_page_config(
    page_title="BankSight Dashboard",
    layout="wide"
)

# Sidebar navigation (THIS DEFINES `page`)
st.sidebar.title("BankSight Navigation")
page = st.sidebar.radio(
    "Go to:",
    [
        "Introduction",
        "View Tables",
        "Filter Data",
        "CRUD Operations",
        "Credit / Debit Simulation",
        "Analytical Insights",
        "About Creator"
    ]
)

# ---------------- INTRODUCTION PAGE ----------------
if page == "Introduction":
    st.markdown("## 🏦 BankSight: Transaction Intelligence Dashboard")
    st.markdown("### 📘 Project Overview")
    st.write(
        "BankSight is a financial analytics system built using **Python, Streamlit, and SQLite**. "
        "It allows users to explore customer, account, transaction, loan, and support data, "
        "perform CRUD operations, simulate deposits and withdrawals, and view analytical insights."
    )

    st.markdown("### 🎯 Objectives")
    st.markdown("""
    - 👤 Understand customer & transaction behavior
    - 🚨 Detect anomalies and potential fraud
    - 🛠 Enable CRUD operations on all datasets
    - 💳 Simulate banking transactions (credit / debit)
    - 📊 Provide analytical insights through dashboards
    """)

elif page == "View Tables":
    st.markdown("## 📊 View Database Tables")
    # Get DB connection
    conn = get_connection()
    # Fetch table names
    tables_df = pd.read_sql(
        "SELECT name FROM sqlite_master WHERE type='table';",
        conn
    )
    table_names = tables_df["name"].tolist()
    # Dropdown to select table
    selected_table = st.selectbox(
        "Select a table",
        table_names
    )
    # Read selected table data
    query = f"SELECT * FROM {selected_table}"
    df = pd.read_sql(query, conn)
    # Show table
    st.dataframe(df)
    # Close DB
    conn.close()

elif page == "Filter Data":
    st.markdown("## 🔍 Filter Data")
    conn = get_connection()
    # Fetch all table names
    tables = pd.read_sql(
        "SELECT name FROM sqlite_master WHERE type='table';",
        conn
    )["name"].tolist()
    table = st.selectbox("Select Table", tables)
    # Load selected table
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    st.markdown("### Apply Filters")
    filtered_df = df.copy()
    for col in df.columns:
        options = sorted(
            df[col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )
        selected_values = st.multiselect(
            label=col.replace("_", " ").title(),
            options=options,
            default=[]
        )
        if selected_values:
            filtered_df = filtered_df[
                filtered_df[col].astype(str).isin(selected_values)
            ]
    st.markdown("### Filtered Result")
    st.dataframe(filtered_df, use_container_width=True)
    conn.close()

elif page == "CRUD Operations":
    st.markdown("## 🛠️ CRUD Operations")
    conn = get_connection()
    # --- Select Table ---
    tables = pd.read_sql(
        "SELECT name FROM sqlite_master WHERE type='table';",
        conn
    )["name"].tolist()
    table = st.selectbox("Select Table", tables)
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    primary_key = df.columns[0]
    # --- Operation Selection ---
    operation = st.radio(
        "Select Operation",
        ["View", "Add", "Update", "Delete"],
        horizontal=False
    )
    st.markdown("---")
    # ================= VIEW =================
    if operation == "View":
        st.markdown("### 📄 View Records")
        st.dataframe(df, use_container_width=True)
    # ================= ADD =================
    elif operation == "Add":
        st.markdown("### ➕ Add Record")
        new_data = {}
        for col in df.columns:
            new_data[col] = st.text_input(col)
        if st.button("Add Record"):
            cols = ", ".join(new_data.keys())
            placeholders = ", ".join(["?"] * len(new_data))
            values = list(new_data.values())
            conn.execute(
                f"INSERT INTO {table} ({cols}) VALUES ({placeholders})",
                values
            )
            conn.commit()
            st.success("✅ Record added successfully")
            st.markdown("### 📄 Current Table")
            st.dataframe(pd.read_sql(f"SELECT * FROM {table}", conn))
    # ================= UPDATE =================
    elif operation == "Update":
        st.markdown("### ✏️ Update Record")
        record_id = st.selectbox(
            f"Select {primary_key}",
            df[primary_key].astype(str).tolist()
        )
        record = df[df[primary_key].astype(str) == str(record_id)].iloc[0]
        updated_data = {}
        for col in df.columns:
            updated_data[col] = st.text_input(col, str(record[col]))
        if st.button("Update Record"):
            set_clause = ", ".join([f"{col}=?" for col in df.columns])
            values = list(updated_data.values()) + [record_id]
            conn.execute(
                f"""
                UPDATE {table}
                SET {set_clause}
                WHERE {primary_key}=?
                """,
                values
            )
            conn.commit()
            st.success("✅ Record updated successfully")
            st.markdown("### 📄 Updated Table")
            st.dataframe(pd.read_sql(f"SELECT * FROM {table}", conn))
    # ================= DELETE =================
    elif operation == "Delete":
        st.markdown("### ❌ Delete Record")
        record_id = st.selectbox(
            f"Select {primary_key} to delete",
            df[primary_key].astype(str).tolist()
        )
        if st.button("Delete Record"):
            conn.execute(
                f"DELETE FROM {table} WHERE {primary_key}=?",
                (record_id,)
            )
            conn.commit()
            st.warning("⚠️ Record deleted")
            st.markdown("### 📄 Updated Table")
            st.dataframe(pd.read_sql(f"SELECT * FROM {table}", conn))
    conn.close()

elif page == "Credit / Debit Simulation":
    st.markdown("## 💰 Deposit / Withdraw Money")
    conn = get_connection()
    accounts_df = pd.read_sql("SELECT * FROM accounts", conn)
    account_id = st.text_input("Enter Account ID", value="C0001")
    amount = st.number_input("Enter Amount (₹)", min_value=0.0, step=100.0)
    action = st.radio(
        "Select Action",
        ["Check Balance", "Deposit", "Withdraw"]
    )
    if st.button("Submit"):
        account = accounts_df[accounts_df["customer_id"] == account_id]
        if account.empty:
            st.error("❌ Account not found")
        else:
            current_balance = float(account["account_balance"].values[0])
            # ✅ CHECK BALANCE
            if action == "Check Balance":
                st.success(f"💰 Current Balance: ₹ {current_balance:,.2f}")
            # ➕ DEPOSIT
            elif action == "Deposit":
                new_balance = current_balance + amount
                conn.execute(
                    "UPDATE accounts SET account_balance=? WHERE customer_id=?",
                    (new_balance, account_id)
                )
                conn.execute(
                    """
                    INSERT INTO transactions (customer_id, txn_type, amount, txn_time, status)
                    VALUES (?, 'CREDIT', ?, datetime('now'), 'SUCCESS')
                    """,
                    (account_id, amount)
                )
                conn.commit()
                st.success(f"✅ Deposit Successful | New Balance: ₹ {new_balance:,.2f}")
            # ➖ WITHDRAW
            elif action == "Withdraw":
                if amount > current_balance:
                    st.error("❌ Insufficient Balance")
                else:
                    new_balance = current_balance - amount
                    conn.execute(
                        "UPDATE accounts SET account_balance=? WHERE customer_id=?",
                        (new_balance, account_id)
                    )
                    conn.execute(
                        """
                        INSERT INTO transactions (customer_id, txn_type, amount, txn_time, status)
                        VALUES (?, 'DEBIT', ?, datetime('now'), 'SUCCESS')
                        """,
                        (account_id, amount)
                    )
                    conn.commit()
                    st.success(f"✅ Withdrawal Successful | New Balance: ₹ {new_balance:,.2f}")
            # 🔹 Show updated balance
            updated = pd.read_sql(
                f"""
                SELECT customer_id, account_balance
                FROM accounts
                WHERE customer_id='{account_id}'
                """,
                conn
            )
            if not updated.empty:
                st.info(f"💳 Current Balance: ₹ {updated['account_balance'].values[0]:,.2f}")
    conn.close()

elif page == "Analytical Insights":
    st.markdown("## 📊 Analytical Insights")
    conn = get_connection()
    question = st.selectbox(
        "Select Analytical Question",
        [
            "Q1: Customers count & avg balance by city",
            "Q2: Total balance overall",
            "Q3: Top 10 customers by balance",
            "Q4: Total transactions by type",
            "Q5: Failed transactions list",
            "Q6: Customers with no transactions",
            "Q7: High value transactions (>100000)",
            "Q8: Average transaction amount per customer",
            "Q9: Recently updated accounts",
            "Q10: Inactive customers",
            "Q11: Total transactions per customer",
            "Q12: Customers with multiple accounts",
            "Q13: Transactions by status",
            "Q14: Total balance by city",
            "Q15: Customers joined per year"
        ]
    )

    # Q1
    if question.startswith("Q1"):
        df = pd.read_sql("""
        SELECT c.city,
               COUNT(DISTINCT c.customer_id) AS total_customers,
               ROUND(AVG(a.account_balance), 2) AS avg_balance
        FROM customers c
        JOIN accounts a ON c.customer_id = a.customer_id
        GROUP BY c.city
        """, conn)
    # Q2
    elif question.startswith("Q2"):
        df = pd.read_sql("""
        SELECT ROUND(SUM(account_balance), 2) AS total_balance
        FROM accounts
        """, conn)
    # Q3
    elif question.startswith("Q3"):
        df = pd.read_sql("""
        SELECT c.customer_id, c.name,
               ROUND(a.account_balance, 2) AS balance
        FROM customers c
        JOIN accounts a ON c.customer_id = a.customer_id
        ORDER BY balance DESC
        LIMIT 10
        """, conn)
    # Q4
    elif question.startswith("Q4"):
        df = pd.read_sql("""
        SELECT txn_type,
               COUNT(*) AS total_transactions
        FROM transactions
        GROUP BY txn_type
        """, conn)
    # Q5
    elif question.startswith("Q5"):
        df = pd.read_sql("""
        SELECT *
        FROM transactions
        WHERE status = 'FAILED'
        """, conn)
    # Q6
    elif question.startswith("Q6"):
        df = pd.read_sql("""
        SELECT c.customer_id, c.name
        FROM customers c
        LEFT JOIN transactions t
          ON c.customer_id = t.customer_id
        WHERE t.customer_id IS NULL
        """, conn)
    # Q7
    elif question.startswith("Q7"):
        df = pd.read_sql("""
        SELECT *
        FROM transactions
        WHERE amount > 100000
        """, conn)
    # Q8
    elif question.startswith("Q8"):
        df = pd.read_sql("""
        SELECT customer_id,
               ROUND(AVG(amount), 2) AS avg_transaction_amount
        FROM transactions
        GROUP BY customer_id
        """, conn)
    # Q9
    elif question.startswith("Q9"):
        df = pd.read_sql("""
        SELECT *
        FROM accounts
        ORDER BY last_updated DESC
        LIMIT 10
        """, conn)
    # Q10
    elif question.startswith("Q10"):
        df = pd.read_sql("""
        SELECT c.customer_id, c.name
        FROM customers c
        LEFT JOIN transactions t
          ON c.customer_id = t.customer_id
        WHERE t.customer_id IS NULL
        """, conn)
    # Q11
    elif question.startswith("Q11"):
        df = pd.read_sql("""
        SELECT customer_id,
               COUNT(*) AS transaction_count
        FROM transactions
        GROUP BY customer_id
        """, conn)
    # Q12
    elif question.startswith("Q12"):
        df = pd.read_sql("""
        SELECT customer_id,
               COUNT(*) AS account_count
        FROM accounts
        GROUP BY customer_id
        HAVING COUNT(*) > 1
        """, conn)
    # Q13
    elif question.startswith("Q13"):
        df = pd.read_sql("""
        SELECT status,
               COUNT(*) AS total_transactions
        FROM transactions
        GROUP BY status
        """, conn)
    # Q14
    elif question.startswith("Q14"):
        df = pd.read_sql("""
        SELECT c.city,
               ROUND(SUM(a.account_balance), 2) AS total_balance
        FROM customers c
        JOIN accounts a ON c.customer_id = a.customer_id
        GROUP BY c.city
        ORDER BY total_balance DESC
        """, conn)
    # Q15
    elif question.startswith("Q15"):
        df = pd.read_sql("""
        SELECT SUBSTR(join_date, 1, 4) AS join_year,
               COUNT(*) AS total_customers
        FROM customers
        GROUP BY join_year
        ORDER BY join_year
        """, conn)

    st.dataframe(df, width="stretch")
    conn.close()

elif page == "About Creator":
    st.markdown("## 👨💻 About the Creator")
    st.markdown("""
    **Name:** Madhana Sankar S
    **Role:** Outcome Associate, Madhi Foundation
    **Previous Organization:** Team Everest
    **Email:** 📧 madhanasankar09@gmail.com

    ---
    💡 **About Me**
    Passionate social worker with a strong interest in **tech-based learning**.
    Actively exploring how **data, analytics, and technology** can be leveraged to create meaningful social impact and improve learning outcomes.
    """)
