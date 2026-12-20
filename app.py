
import streamlit as st
import csv
from pathlib import Path
from datetime import datetime
import pandas as pd

# ==========================================
# JPS WATCH INTELLIGENCE
# VERSION 0.4
# ==========================================

st.set_page_config(
    page_title="JPS WATCH INTELLIGENCE",
    page_icon="⌚",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "watches.csv"

REQUIRED_COLUMNS = [
    "brand",
    "model",
    "reference",
    "category",
    "data_status"
]


# ==========================================
# DATABASE
# ==========================================

def load_watches():
    if not CSV_FILE.exists():
        return [], "watches.csv not found."

    try:
        with open(
            CSV_FILE,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:
                return [], "CSV has no headers."

            headers = [
                name.strip().lower()
                for name in reader.fieldnames
            ]

            if not all(
                column in headers
                for column in REQUIRED_COLUMNS
            ):
                return [], "CSV columns are invalid."

            reader.fieldnames = headers

            watches = []

            for row in reader:
                item = {
                    key: (row.get(key) or "").strip()
                    for key in REQUIRED_COLUMNS
                }

                if item["brand"] and item["model"]:
                    watches.append(item)

            return watches, None

    except Exception as error:
        return [], str(error)


watches, database_error = load_watches()


# ==========================================
# HEADER
# ==========================================

st.title("⌚ JPS WATCH INTELLIGENCE")

st.caption("GLOBAL WATCH MARKET ANALYTICS")

st.divider()


# ==========================================
# NAVIGATION
# ==========================================

page = st.sidebar.radio(
    "INTELLIGENCE MODULES",
    [
        "Dashboard",
        "Watch Market Scanner",
        "Currency Intelligence",
        "Opportunity Calculator",
        "Liquidity Ranking",
        "Intelligence Report"
    ]
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.header("Global Market Overview")

    if database_error:
        st.error(database_error)
    else:
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Watches",
            len(watches)
        )

        col2.metric(
            "Brands",
            len(set(w["brand"] for w in watches))
        )

        col3.metric(
            "Categories",
            len(set(w["category"] for w in watches))
        )

        st.divider()

        st.subheader("Watch Database")

        if watches:
            st.dataframe(
                pd.DataFrame(watches),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No watches registered yet.")

    st.divider()

    st.subheader("Platform Status")

    st.success("JPS Intelligence Engine operational")

    st.caption("Version 0.4 | Manual market data architecture")


# ==========================================
# WATCH MARKET SCANNER
# ==========================================

elif page == "Watch Market Scanner":

    st.header("Watch Market Scanner")

    if database_error:
        st.error(database_error)

    elif not watches:
        st.warning("No watches available.")

    else:
        df = pd.DataFrame(watches)

        search = st.text_input(
            "Search brand, model or reference"
        )

        brands = ["All"] + sorted(
            df["brand"].unique().tolist()
        )

        categories = ["All"] + sorted(
            df["category"].unique().tolist()
        )

        col1, col2 = st.columns(2)

        selected_brand = col1.selectbox(
            "Brand",
            brands
        )

        selected_category = col2.selectbox(
            "Category",
            categories
        )

        filtered = df.copy()

        if selected_brand != "All":
            filtered = filtered[
                filtered["brand"] == selected_brand
            ]

        if selected_category != "All":
            filtered = filtered[
                filtered["category"] == selected_category
            ]

        if search:
            mask = filtered.apply(
                lambda row: search.lower() in " ".join(
                    str(value) for value in row
                ).lower(),
                axis=1
            )

            filtered = filtered[mask]

        st.metric("Matching Watches", len(filtered))

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        if not filtered.empty:
            st.divider()

            selected = st.selectbox(
                "Select a watch for details",
                filtered.index,
                format_func=lambda i:
                    f"{filtered.loc[i, 'brand']} "
                    f"{filtered.loc[i, 'model']} "
                    f"({filtered.loc[i, 'reference']})"
            )

            watch = filtered.loc[selected]

            st.subheader(
                f"{watch['brand']} {watch['model']}"
            )

            st.write("Reference:", watch["reference"])
            st.write("Category:", watch["category"])
            st.write("Data status:", watch["data_status"])


# ==========================================
# CURRENCY INTELLIGENCE
# ==========================================

elif page == "Currency Intelligence":

    st.header("Currency Intelligence")

    exchange_rate = st.number_input(
        "USD / BRL Exchange Rate",
        min_value=0.01,
        value=5.50,
        step=0.05,
        format="%.2f"
    )

    usd_amount = st.number_input(
        "Amount in USD",
        min_value=0.0,
        value=1000.0,
        step=100.0
    )

    brl_amount = usd_amount * exchange_rate

    col1, col2 = st.columns(2)

    col1.metric(
        "USD Value",
        f"US$ {usd_amount:,.2f}"
    )

    col2.metric(
        "BRL Equivalent",
        f"R$ {brl_amount:,.2f}"
    )

    st.caption(
        "Manual exchange rate. No external exchange-rate API connected."
    )


# ==========================================
# OPPORTUNITY CALCULATOR
# ==========================================

elif page == "Opportunity Calculator":

    st.header("Opportunity Calculator")

    st.caption(
        "Calculate watch acquisition and resale opportunities."
    )

    col1, col2 = st.columns(2)

    with col1:
        purchase = st.number_input(
            "Acquisition Price (USD)",
            min_value=0.0,
            value=5000.0,
            step=100.0
        )

        expenses = st.number_input(
            "Additional Expenses (USD)",
            min_value=0.0,
            value=0.0,
            step=50.0
        )

    with col2:
        resale = st.number_input(
            "Estimated Resale Price (USD)",
            min_value=0.0,
            value=6500.0,
            step=100.0
        )

        commission = st.number_input(
            "Sales Commission (%)",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=0.5
        )

    exchange_rate = st.number_input(
        "USD / BRL Exchange Rate",
        min_value=0.01,
        value=5.50,
        step=0.05,
        key="calculator_exchange"
    )

    total_cost = purchase + expenses

    commission_value = resale * commission / 100

    net_resale = resale - commission_value

    profit = net_resale - total_cost

    roi = (
        profit / total_cost * 100
        if total_cost > 0
        else 0
    )

    st.divider()

    st.subheader("Investment Analysis")

    a, b, c = st.columns(3)

    a.metric(
        "Total Cost",
        f"US$ {total_cost:,.2f}"
    )

    b.metric(
        "Estimated Profit",
        f"US$ {profit:,.2f}"
    )

    c.metric(
        "Return on Cost",
        f"{roi:.2f}%"
    )

    st.write(
        "Total Cost (BRL):",
        f"R$ {total_cost * exchange_rate:,.2f}"
    )

    st.write(
        "Estimated Profit (BRL):",
        f"R$ {profit * exchange_rate:,.2f}"
    )

    st.write(
        "Net Resale Value:",
        f"US$ {net_resale:,.2f}"
    )

    if profit > 0:
        st.success("Positive estimated profit.")

    elif profit < 0:
        st.error("Estimated loss.")

    else:
        st.warning("Break-even operation.")


# ==========================================
# LIQUIDITY RANKING
# ==========================================

elif page == "Liquidity Ranking":

    st.header("Watch Liquidity Ranking")

    st.caption(
        "Manual liquidity assessment. Scores are not verified market data."
    )

    if database_error or not watches:
        st.warning("Watch database unavailable.")

    else:
        if "liquidity_scores" not in st.session_state:
            st.session_state.liquidity_scores = {}

        watch_options = {
            f"{w['brand']} {w['model']} ({w['reference']})":
            f"{w['brand']}|{w['reference']}"
            for w in watches
        }

        selected_name = st.selectbox(
            "Select watch",
            list(watch_options.keys())
        )

        score = st.slider(
            "Estimated Liquidity Score",
            min_value=1,
            max_value=10,
            value=5
        )

        if st.button("Save Liquidity Score"):
            key = watch_options[selected_name]

            st.session_state.liquidity_scores[key] = {
                "watch": selected_name,
                "score": score
            }

            st.success("Liquidity score saved for this session.")

        st.divider()

        st.subheader("Liquidity Leaderboard")

        ranking = sorted(
            st.session_state.liquidity_scores.values(),
            key=lambda item: item["score"],
            reverse=True
        )

        if ranking:
            st.dataframe(
                pd.DataFrame(ranking),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No liquidity scores registered yet.")


# ==========================================
# INTELLIGENCE REPORT
# ==========================================

elif page == "Intelligence Report":

    st.header("JPS Intelligence Report")

    if database_error:
        st.error(database_error)

    else:
        total_watches = len(watches)

        brands = sorted(
            set(w["brand"] for w in watches)
        )

        categories = sorted(
            set(w["category"] for w in watches)
        )

        report = f"""
JPS WATCH INTELLIGENCE
GLOBAL WATCH MARKET ANALYTICS

Report generated:
{datetime.now().strftime("%Y-%m-%d %H:%M")}

TOTAL WATCHES: {total_watches}

BRANDS:
{chr(10).join(brands)}

CATEGORIES:
{chr(10).join(categories)}

WATCH DATABASE:
"""

        for watch in watches:
            report += (
                f"\n{watch['brand']} | "
                f"{watch['model']} | "
                f"{watch['reference']} | "
                f"{watch['category']}"
            )

        st.metric(
            "Registered Watches",
            total_watches
        )

        st.download_button(
            "Download Intelligence Report",
            data=report,
            file_name="JPS_Intelligence_Report.txt",
            mime="text/plain"
        )

        st.download_button(
            "Download Watch Database CSV",
            data=pd.DataFrame(watches).to_csv(
                index=False
            ),
            file_name="JPS_Watch_Database.csv",
            mime="text/csv"
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "JPS WATCH INTELLIGENCE | VERSION 0.4"
)

st.caption(
    "Global Watch Market Analytics Platform"
)
