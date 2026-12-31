# C:\spark_project\app.py
# Big Data Sales Analytics Dashboard (Reads from SQLite in READ-ONLY mode)
import os
import re
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(
    page_title="Olist Executive Sales Analytics",
    page_icon="📊",
    layout="wide",
)

DB_PATH = r"C:\spark_project\olist_analytics.db"
CHARTS_DIR = r"C:\spark_project\charts"


# ---------- Database Helper (Read-Only + Parameterized Queries) ----------
def get_readonly_connection():
    """Open SQLite in strict read-only URI mode so the app can never alter data."""
    if not os.path.exists(DB_PATH):
        st.error(f"Database not found at `{DB_PATH}`. Run Cell 15 in the notebook first.")
        st.stop()
    uri_path = DB_PATH.replace("\\", "/")
    return sqlite3.connect(f"file:{uri_path}?mode=ro", uri=True)


@st.cache_data(ttl=300)
def run_query(sql: str, params: tuple = ()) -> pd.DataFrame:
    """Execute a read-only parameterized SQL query and return a DataFrame."""
    conn = get_readonly_connection()
    try:
        return pd.read_sql_query(sql, conn, params=params)
    finally:
        conn.close()


def is_safe_select(query: str) -> bool:
    """Allow only single read-only SELECT / WITH queries in the SQL Explorer."""
    cleaned = query.strip().rstrip(";").strip()
    if not cleaned or ";" in cleaned:
        return False
    if not re.match(r"^(SELECT|WITH)\b", cleaned, flags=re.IGNORECASE):
        return False
    forbidden = r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|DETACH|PRAGMA|REPLACE|VACUUM)\b"
    if re.search(forbidden, cleaned, flags=re.IGNORECASE):
        return False
    return True


def show_chart(filename: str, caption: str):
    path = os.path.join(CHARTS_DIR, filename)
    if os.path.exists(path):
        st.image(path, caption=caption, use_container_width=True)
    else:
        st.warning(f"Chart `{filename}` not found in `{CHARTS_DIR}`. Run Cell 16 in the notebook first.")


# ---------- Sidebar Navigation ----------
st.sidebar.title("📊 Sales Analytics")
st.sidebar.caption("PySpark → Parquet → SQLite → Streamlit")

page = st.sidebar.radio(
    "Navigate",
    [
        "Executive Read-Out (C-Suite)",
        "Overview & Revenue",
        "Products & States",
        "Customers & RFM",
        "Scalability Benchmark",
        "SQL Explorer",
    ],
)

st.sidebar.markdown("---")
st.sidebar.success("DB Mode: **Read-Only (`mode=ro`)**")


# ---------- Page 0: Executive Read-Out (C-Suite) ----------
if page == "Executive Read-Out (C-Suite)":
    st.title("Executive Sales & Customer Analytics Read-Out")
    st.caption("Boardroom Summary • Olist Brazilian E-Commerce • Delivered Orders Only • Powered by PySpark & SQLite")

    yearly = run_query("SELECT * FROM yearly_revenue ORDER BY order_year")
    cats = run_query("SELECT * FROM top_categories ORDER BY revenue DESC")
    patterns = run_query("SELECT * FROM customer_patterns")

    total_rev = float(yearly["product_revenue"].sum())
    total_orders = int(yearly["total_orders"].sum())
    aov = total_rev / total_orders if total_orders > 0 else 0

    repeat_row = patterns[patterns["buyer_type"] == "Repeat Buyer"]
    repeat_pct = float(repeat_row["pct_customers"].iloc[0]) if not repeat_row.empty else 0.0

    cats["cum_pct"] = cats["revenue"].cumsum() / cats["revenue"].sum() * 100
    pareto_80 = int((cats["cum_pct"] <= 80).sum()) + 1

    # KPI Strip
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Product Revenue", f"BRL {total_rev/1e6:,.2f}M")
    k2.metric("Delivered Orders", f"{total_orders:,}")
    k3.metric("Avg Order Value", f"BRL {aov:,.2f}")
    k4.metric("Repeat Buyers", f"{repeat_pct:.2f}%")
    k5.metric("Pareto 80% Drivers", f"{pareto_80} / {len(cats)} cats")

    # BLUF Callout computed live from DB
    st.info(
        f"**Bottom Line Up Front:** Out of **{len(cats)}** product categories, just **{pareto_80}** drive **80%** of delivered product revenue. "
        f"Current repeat-buyer share stands at **{repeat_pct:.2f}%**, highlighting customer retention as the single largest growth lever."
    )

    st.subheader("1. Revenue Momentum & Category Concentration")
    c1, c2 = st.columns(2)
    with c1:
        show_chart(
            "exec_revenue_momentum.png",
            "Monthly Revenue + 3-Month Rolling Average & MoM Growth (%)",
        )
    with c2:
        show_chart(
            "exec_pareto_categories.png",
            "Pareto (80/20) Revenue Concentration Across Top 20 Categories",
        )

    st.subheader("2. Quality Risk Matrix & Customer Retention")
    c3, c4 = st.columns(2)
    with c3:
        show_chart(
            "exec_portfolio_matrix.png",
            "Portfolio Matrix: Avg Price vs. Avg Review Score (Bubble Size = Revenue)",
        )
    with c4:
        show_chart(
            "exec_cohort_heatmap.png",
            "Customer Cohort Retention Heatmap (Last 12 Acquisition Cohorts)",
        )

    st.subheader("3. Prioritized Action Roadmap")
    roadmap = pd.DataFrame([
        {"Priority": "P1 (Immediate)", "Initiative": "Win-back & loyalty campaigns for high-monetary / at-risk RFM clusters", "Target Metric": "Repeat Buyer %", "Owner": "CMO / CRM", "Effort": "Low"},
        {"Priority": "P1 (Immediate)", "Initiative": "Audit seller SLAs in High-Revenue / Low-Rating matrix quadrant", "Target Metric": "Avg Review Score", "Owner": "COO / Quality", "Effort": "Medium"},
        {"Priority": "P2 (Quarter)", "Initiative": "Protect supply & pricing for Pareto 80% core categories", "Target Metric": "Fill Rate / Margin", "Owner": "VP Merchandising", "Effort": "Medium"},
        {"Priority": "P2 (Quarter)", "Initiative": "Optimize freight routing for high-delay regional states", "Target Metric": "Avg Delivery Days", "Owner": "VP Logistics", "Effort": "High"},
        {"Priority": "P3 (Platform)", "Initiative": "Add HDFS/YARN or PostgreSQL/DuckDB + scheduled ETL", "Target Metric": "Refresh SLA", "Owner": "Head of Data", "Effort": "Medium–High"},
    ])
    st.dataframe(roadmap, use_container_width=True, hide_index=True)


# ---------- Page 1: Overview & Revenue ----------
elif page == "Overview & Revenue":
    st.title("Big Data Sales Analytics Dashboard")
    st.caption("Olist Brazilian E-Commerce Dataset • Delivered Orders Only • Powered by PySpark & SQLite")

    yearly = run_query("SELECT * FROM yearly_revenue ORDER BY order_year")
    monthly = run_query("SELECT * FROM monthly_revenue ORDER BY order_year, order_month")
    payments = run_query("SELECT * FROM payment_summary ORDER BY total_paid DESC")

    total_rev = yearly["product_revenue"].sum()
    total_orders = int(yearly["total_orders"].sum())
    total_customers = int(yearly["unique_customers"].sum())
    aov = total_rev / total_orders if total_orders > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Product Revenue (BRL)", f"{total_rev:,.2f}")
    c2.metric("Delivered Orders", f"{total_orders:,}")
    c3.metric("Yearly Unique Customers*", f"{total_customers:,}")
    c4.metric("Avg Order Value (BRL)", f"{aov:,.2f}")
    st.caption("*Sum of yearly unique customers; a repeat buyer across years is counted once per year.")

    st.subheader("Monthly Revenue Trend")
    monthly["ym"] = (
        monthly["order_year"].astype(str) + "-" + monthly["order_month"].astype(str).str.zfill(2)
    )
    st.line_chart(monthly.set_index("ym")["revenue"])

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Yearly Revenue Summary")
        st.dataframe(yearly, use_container_width=True, hide_index=True)

    with col_b:
        st.subheader("Orders by Payment Type")
        payments["primary_payment_type"] = payments["primary_payment_type"].fillna("unknown")
        st.bar_chart(payments.set_index("primary_payment_type")["orders"])

    with st.expander("View Monthly Revenue Table (with MoM Growth & Running Total)"):
        st.dataframe(monthly, use_container_width=True, hide_index=True)


# ---------- Page 2: Products & States (Parameterized Filters) ----------
elif page == "Products & States":
    st.title("Products & Regional Sales")

    years = run_query("SELECT DISTINCT order_year FROM sales_fact ORDER BY order_year")["order_year"].tolist()
    states = run_query("SELECT DISTINCT customer_state FROM sales_fact ORDER BY customer_state")["customer_state"].tolist()

    col1, col2 = st.columns(2)
    selected_year = col1.selectbox("Filter by Year", ["All"] + [str(y) for y in years])
    selected_state = col2.selectbox("Filter by Customer State", ["All"] + states)

    clauses = []
    params = []
    if selected_year != "All":
        clauses.append("order_year = ?")
        params.append(int(selected_year))
    if selected_state != "All":
        clauses.append("customer_state = ?")
        params.append(selected_state)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    cat_sql = f"""
        SELECT
            product_category,
            COUNT(*) AS units_sold,
            COUNT(DISTINCT order_id) AS orders,
            ROUND(SUM(price), 2) AS revenue,
            ROUND(AVG(avg_review_score), 2) AS avg_rating
        FROM sales_fact
        {where_sql}
        GROUP BY product_category
        ORDER BY revenue DESC
        LIMIT 10
    """
    top_cats = run_query(cat_sql, tuple(params))

    st.subheader("Top 10 Product Categories (Filtered)")
    if not top_cats.empty:
        st.bar_chart(top_cats.set_index("product_category")["revenue"])
        st.dataframe(top_cats, use_container_width=True, hide_index=True)
    else:
        st.info("No records match the selected filters.")

    st.subheader("Top 3 Categories per Year (Window Function: DENSE_RANK)")
    top3_year = run_query("SELECT * FROM top3_categories_per_year ORDER BY order_year, rnk")
    st.dataframe(top3_year, use_container_width=True, hide_index=True)

    st.subheader("Top 10 Customer States by Revenue (Overall)")
    top_states = run_query("SELECT * FROM top_states ORDER BY revenue DESC LIMIT 10")
    st.bar_chart(top_states.set_index("customer_state")["revenue"])
    st.dataframe(top_states, use_container_width=True, hide_index=True)


# ---------- Page 3: Customers & RFM ----------
elif page == "Customers & RFM":
    st.title("Customer Purchasing Patterns & RFM Segments")

    patterns = run_query("SELECT * FROM customer_patterns ORDER BY customer_count DESC")
    clusters = run_query("SELECT * FROM rfm_cluster_summary ORDER BY cluster")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("One-Time vs Repeat Buyers")
        st.dataframe(patterns, use_container_width=True, hide_index=True)
    with col2:
        st.subheader("Buyer Distribution")
        st.bar_chart(patterns.set_index("buyer_type")["customer_count"])

    st.subheader("RFM KMeans Cluster Profiles (k=4)")
    st.dataframe(clusters, use_container_width=True, hide_index=True)

    rfm_sample = run_query(
        "SELECT recency, monetary, cluster FROM rfm_segments ORDER BY RANDOM() LIMIT 3000"
    )
    st.subheader("RFM Cluster Scatter Plot (Random 3,000-Customer Sample)")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for c in sorted(rfm_sample["cluster"].unique()):
        sub = rfm_sample[rfm_sample["cluster"] == c]
        ax.scatter(sub["recency"], sub["monetary"], s=14, alpha=0.5, label=f"Cluster {c}")
    ax.set_xlabel("Recency (Days Since Last Purchase)")
    ax.set_ylabel("Monetary Value (BRL, log scale)")
    ax.set_yscale("log")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    st.pyplot(fig)


# ---------- Page 4: Scalability Benchmark ----------
elif page == "Scalability Benchmark":
    st.title("PySpark Synthetic Scale Benchmark")
    st.info(
        "This benchmark uses **synthetic replicated rows** (1x, 10x, 25x) strictly to measure "
        "PySpark scalability on millions of rows. Synthetic rows are **never** included in real "
        "Olist business analytics."
    )

    tables = run_query("SELECT name FROM sqlite_master WHERE type='table' AND name='scale_benchmark'")
    if tables.empty:
        st.warning("`scale_benchmark` table not found. Run Cell 14 and Cell 15 in the notebook.")
    else:
        bench = run_query("SELECT * FROM scale_benchmark ORDER BY rows")
        st.dataframe(bench, use_container_width=True, hide_index=True)
        st.bar_chart(bench.set_index("scale")["seconds"])


# ---------- Page 5: Read-Only SQL Explorer ----------
elif page == "SQL Explorer":
    st.title("Read-Only SQL Explorer")
    st.caption("Connected with SQLite URI `mode=ro`. Only single `SELECT` / `WITH` queries are permitted.")

    all_tables = run_query("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")["name"].tolist()
    with st.expander("Available Tables"):
        st.write(", ".join(f"`{t}`" for t in all_tables))

    presets = {
        "Top 10 Highest-Value Orders": """SELECT order_id, order_year, customer_state, COUNT(*) AS items, ROUND(SUM(price), 2) AS order_total
FROM sales_fact
GROUP BY order_id, order_year, customer_state
ORDER BY order_total DESC
LIMIT 10;""",
        "Average Delivery Days by State": """SELECT customer_state, COUNT(DISTINCT order_id) AS orders, ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM sales_fact
WHERE delivery_days IS NOT NULL
GROUP BY customer_state
ORDER BY avg_delivery_days ASC
LIMIT 15;""",
        "Highest-Value Customers (RFM)": """SELECT customer_unique_id, recency, frequency, monetary, cluster
FROM rfm_segments
ORDER BY monetary DESC
LIMIT 15;""",
    }

    choice = st.selectbox("Load Example Query", ["Custom"] + list(presets.keys()))
    default_sql = presets[choice] if choice in presets else "SELECT * FROM yearly_revenue ORDER BY order_year;"

    user_sql = st.text_area("Write your SQL query:", value=default_sql, height=140)
    if st.button("Run Query", type="primary"):
        if not is_safe_select(user_sql):
            st.error("Blocked: Only a single read-only SELECT or WITH query is allowed.")
        else:
            try:
                result_df = run_query(user_sql)
                st.success(f"Returned {len(result_df):,} row(s).")
                st.dataframe(result_df, use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"SQL Error: {e}")