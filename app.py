
import streamlit as st
import csv
from pathlib import Path

st.set_page_config(
    page_title="JPS WATCH INTELLIGENCE",
    page_icon="⌚",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "watches.csv"

@st.cache_data
def load_watches():
    if not CSV_FILE.exists():
        return []

     with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as f:
            content = (line for line in f if line.strip())
            reader = csv.DictReader(content)


        if not reader.fieldnames:
            return []

        reader.fieldnames = [
            name.strip().lower() for name in reader.fieldnames
        ]

        required = [
            "brand", "model", "reference",
            "category", "data_status"
        ]

        if not all(col in reader.fieldnames for col in required):
            return []

        return [
            {
                key: (row.get(key) or "").strip()
                for key in required
            }
            for row in reader
        ]

watches = load_watches()

st.title("⌚ JPS WATCH INTELLIGENCE")
st.caption("GLOBAL WATCH MARKET ANALYTICS")
st.divider()

st.header("Watch Market Scanner")

if not watches:
    st.error("Watch database unavailable. Check watches.csv.")
else:
    brands = sorted(set(w["brand"] for w in watches))
    categories = sorted(set(w["category"] for w in watches))

    search = st.text_input("Search brand, model or reference")

    brand_filter = st.selectbox(
        "Brand",
        ["All brands"] + brands
    )

    category_filter = st.selectbox(
        "Category",
        ["All categories"] + categories
    )

    filtered = []

    for w in watches:
        searchable = (
            w["brand"] + " " +
            w["model"] + " " +
            w["reference"]
        ).lower()

        if search.lower() not in searchable:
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

        col1, col2 = st.columns(2)
        col1.metric("Brand", selected["brand"])
        col2.metric("Reference", selected["reference"])

        st.write("**Model:**", selected["model"])
        st.write("**Category:**", selected["category"])
        st.write("**Data status:**", selected["data_status"])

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
margin = profit / total_cost * 100 if total_cost > 0 else 0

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
    "Watch catalog and investment analysis platform."
)

st.caption("JPS WATCH INTELLIGENCE | VERSION 0.3")
