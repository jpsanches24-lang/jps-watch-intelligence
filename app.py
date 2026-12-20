
import streamlit as st
import csv
from pathlib import Path

st.set_page_config(
    page_title="JPS WATCH INTELLIGENCE",
    page_icon="⌚",
    layout="wide"
)

@st.cache_data
def load_watches():
    file = Path("watches.csv")
    if not file.exists():
        return []

    with open(file, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

watches = load_watches()

st.title("⌚ JPS WATCH INTELLIGENCE")
st.caption("GLOBAL WATCH MARKET ANALYTICS")
st.divider()

st.header("Watch Market Scanner")

if not watches:
    st.error("Watch database not found or empty.")
else:
    brands = sorted(set(w["brand"] for w in watches))
    categories = sorted(set(w["category"] for w in watches))

    search = st.text_input(
        "Search by brand, model or reference"
    )

    brand_filter = st.selectbox(
        "Filter by brand",
        ["All brands"] + brands
    )

    category_filter = st.selectbox(
        "Filter by category",
        ["All categories"] + categories
    )

    filtered = []

    for w in watches:
        text = (
            w["brand"] + " " +
            w["model"] + " " +
            w["reference"]
        ).lower()

        if search.lower() not in text:
            continue

        if brand_filter != "All brands" and w["brand"] != brand_filter:
            continue

        if category_filter != "All categories" and w["category"] != category_filter:
            continue

        filtered.append(w)

    st.write(f"References found: {len(filtered)}")

    if filtered:
        selected = st.selectbox(
            "Select a watch",
            filtered,
            format_func=lambda w: (
                w["brand"] + " | " +
                w["model"] + " | " +
                w["reference"]
            )
        )

        st.subheader("Watch Profile")

        c1, c2 = st.columns(2)
        c1.metric("Brand", selected["brand"])
        c2.metric("Reference", selected["reference"])

        st.write("**Model:**", selected["model"])
        st.write("**Category:**", selected["category"])
        st.write("**Data status:**", selected["data_status"])
    else:
        st.warning("No watches found.")

st.divider()
st.header("Opportunity Calculator")

col1, col2 = st.columns(2)

with col1:
    purchase = st.number_input(
        "Acquisition price (USD)",
        min_value=0.0,
        value=5000.0
    )

    expenses = st.number_input(
        "Additional costs (USD)",
        min_value=0.0,
        value=300.0
    )

with col2:
    resale = st.number_input(
        "Expected resale price (USD)",
        min_value=0.0,
        value=6500.0
    )

    commission = st.number_input(
        "Sales fees (USD)",
        min_value=0.0,
        value=100.0
    )

total_cost = purchase + expenses
profit = resale - commission - total_cost

margin = (
    profit / total_cost * 100
    if total_cost > 0 else 0
)

st.divider()
st.subheader("Investment Analysis")

a, b, c = st.columns(3)
a.metric("Total cost", f"US$ {total_cost:,.2f}")
b.metric("Estimated profit", f"US$ {profit:,.2f}")
c.metric("Return on cost", f"{margin:.2f}%")

if profit > 0:
    st.success("Positive estimated profit.")
elif profit < 0:
    st.error("Estimated loss.")
else:
    st.warning("Break-even operation.")

st.divider()
st.header("JPS Intelligence")

st.write(
    "Watch catalog connected successfully. "
    "Market pricing and historical analytics "
    "will be added in future versions."
)

st.caption("JPS WATCH INTELLIGENCE | VERSION 0.2")
