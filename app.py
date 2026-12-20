
import csv
import json
import urllib.request
from pathlib import Path

import streamlit as st

# =========================================================
# JPS WATCH INTELLIGENCE | VERSION 0.5
# =========================================================

st.set_page_config(
    page_title="JPS WATCH INTELLIGENCE",
    page_icon="⌚",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "watches.csv"
API_URL = "https://api.frankfurter.dev/v2/rate/usd/brl"


# =========================================================
# DATA ENGINE
# =========================================================

@st.cache_data(ttl=3600)
def load_watches():

    if not CSV_FILE.exists():
        return [], "watches.csv was not found."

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
                str(name).strip().lower()
                for name in reader.fieldnames
            ]

            required = [
                "brand",
                "model",
                "reference",
                "category",
                "data_status"
            ]

            missing = [
                column for column in required
                if column not in headers
            ]

            if missing:
                return [], "Missing CSV columns: " + ", ".join(missing)

            rows = []

            for raw_row in reader:

                row = {}

                for key, value in raw_row.items():

                    if key is not None:
                        row[str(key).strip().lower()] = (
                            value or ""
                        ).strip()

                if any(row.get(column, "") for column in required):

                    rows.append({
                        column: row.get(column, "")
                        for column in headers
                    })

            return rows, None

    except Exception as error:
        return [], f"Could not read watches.csv: {error}"


# =========================================================
# AUTOMATIC CURRENCY ENGINE
# =========================================================

@st.cache_data(ttl=3600)
def get_usd_brl_rate():

    request = urllib.request.Request(
        API_URL,
        headers={
            "User-Agent": "JPS-Watch-Intelligence/0.5"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=12
    ) as response:

        payload = json.loads(
            response.read().decode("utf-8")
        )

    rate = float(payload["rate"])
    date = str(payload["date"])

    if rate <= 0:
        raise ValueError("Invalid exchange rate.")

    return rate, date


watches, csv_error = load_watches()

try:

    usd_brl, fx_date = get_usd_brl_rate()

    fx_source_ok = True
    fx_error = None

except Exception as error:

    usd_brl = 5.50
    fx_date = None
    fx_source_ok = False
    fx_error = str(error)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

st.sidebar.title("⌚ JPS WATCH INTELLIGENCE")

st.sidebar.caption("INTELLIGENCE MODULES")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Watch Market Scanner",
        "Currency Intelligence",
        "Opportunity Calculator",
        "Liquidity Ranking",
        "Intelligence Report"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

if fx_source_ok:

    st.sidebar.metric(
        "USD / BRL",
        f"R$ {usd_brl:,.4f}"
    )

    st.sidebar.caption(
        f"Reference date: {fx_date}"
    )

else:

    st.sidebar.warning(
        "Automatic FX quote unavailable."
    )

    st.sidebar.caption(
        "Using temporary fallback of R$ 5.50."
    )

st.sidebar.caption(
    "JPS WATCH INTELLIGENCE | VERSION 0.5"
)


# =========================================================
# MAIN HEADER
# =========================================================

st.title("⌚ JPS WATCH INTELLIGENCE")

st.caption(
    "GLOBAL WATCH MARKET ANALYTICS"
)

st.divider()


# =========================================================
# 1. DASHBOARD
# =========================================================

if page == "Dashboard":

    st.header("Global Market Overview")

    if csv_error:

        st.error(csv_error)

    else:

        total_watches = len(watches)

        total_brands = len({
            w.get("brand", "")
            for w in watches
            if w.get("brand")
        })

        total_categories = len({
            w.get("category", "")
            for w in watches
            if w.get("category")
        })

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Watches",
            total_watches
        )

        c2.metric(
            "Brands",
            total_brands
        )

        c3.metric(
            "Categories",
            total_categories
        )

        st.divider()

        st.subheader("Catalog Coverage")

        if watches:

            brand_counts = {}

            for watch in watches:

                brand = watch.get(
                    "brand",
                    "Unknown"
                ) or "Unknown"

                brand_counts[brand] = (
                    brand_counts.get(brand, 0) + 1
                )

            chart_data = {
                "Brand": list(brand_counts.keys()),
                "References": list(brand_counts.values())
            }

            st.bar_chart(
                chart_data,
                x="Brand",
                y="References"
            )

        else:

            st.info("The watch catalog is empty.")

    st.divider()

    st.subheader("Platform Status")

    st.success(
        "JPS Intelligence Engine operational"
    )

    if fx_source_ok:

        st.caption(
            f"Currency feed connected. Latest reference date: {fx_date}."
        )

    else:

        st.warning(
            "Currency feed temporarily unavailable."
        )


# =========================================================
# 2. WATCH MARKET SCANNER
# =========================================================

elif page == "Watch Market Scanner":

    st.header("Watch Market Scanner")

    if csv_error:

        st.error(csv_error)

    elif not watches:

        st.warning(
            "No watch references are available."
        )

    else:

        search = st.text_input(
            "Search brand, model or reference"
        )

        brands = sorted({
            w.get("brand", "")
            for w in watches
            if w.get("brand")
        })

        categories = sorted({
            w.get("category", "")
            for w in watches
            if w.get("category")
        })

        col1, col2 = st.columns(2)

        with col1:

            brand_filter = st.selectbox(
                "Brand",
                ["All"] + brands
            )

        with col2:

            category_filter = st.selectbox(
                "Category",
                ["All"] + categories
            )

        filtered = []

        query = search.strip().lower()

        for watch in watches:

            searchable = " ".join([
                watch.get("brand", ""),
                watch.get("model", ""),
                watch.get("reference", "")
            ]).lower()

            if query and query not in searchable:
                continue

            if (
                brand_filter != "All"
                and watch.get("brand") != brand_filter
            ):
                continue

            if (
                category_filter != "All"
                and watch.get("category") != category_filter
            ):
                continue

            filtered.append(watch)

        st.metric(
            "Matching Watches",
            len(filtered)
        )

        if filtered:

            st.dataframe(
                [
                    {
                        "brand": w.get("brand", ""),
                        "model": w.get("model", ""),
                        "reference": w.get("reference", ""),
                        "category": w.get("category", ""),
                        "data_status": w.get("data_status", "")
                    }
                    for w in filtered
                ],
                use_container_width=True,
                hide_index=True
            )

            selected = st.selectbox(
                "Select a watch for profile",
                filtered,
                format_func=lambda w: (
                    f'{w.get("brand", "")} | '
                    f'{w.get("model", "")} | '
                    f'{w.get("reference", "")}'
                )
            )

            st.subheader("Watch Profile")

            p1, p2, p3 = st.columns(3)

            p1.metric(
                "Brand",
                selected.get("brand", "—")
            )

            p2.metric(
                "Reference",
                selected.get("reference", "—")
            )

            p3.metric(
                "Category",
                selected.get("category", "—")
            )

            st.write(
                "**Model:**",
                selected.get("model", "—")
            )

            st.write(
                "**Data status:**",
                selected.get("data_status", "—")
            )

        else:

            st.info(
                "No watches match the selected filters."
            )


# =========================================================
# 3. CURRENCY INTELLIGENCE
# =========================================================

elif page == "Currency Intelligence":

    st.header("Currency Intelligence")

    st.subheader(
        "USD / BRL Exchange Rate"
    )

    if fx_source_ok:

        st.success(
            "Automatic exchange-rate feed connected."
        )

        st.metric(
            "USD / BRL",
            f"R$ {usd_brl:,.4f}"
        )

        st.caption(
            f"Reference rate published on {fx_date}. "
            "Source: Frankfurter API."
        )

    else:

        st.error(
            "Could not retrieve the automatic exchange rate."
        )

        st.caption(
            f"Technical detail: {fx_error}"
        )

        st.info(
            "A temporary manual rate is available below."
        )

    if st.button("Refresh exchange rate now"):

        get_usd_brl_rate.clear()

        st.rerun()

    st.divider()

    st.subheader(
        "Currency Converter"
    )

    amount_usd = st.number_input(
        "Amount in USD",
        min_value=0.0,
        value=1000.0,
        step=100.0,
        format="%.2f"
    )

    if not fx_source_ok:

        usd_brl = st.number_input(
            "Temporary manual USD / BRL rate",
            min_value=0.0001,
            value=5.50,
            step=0.01,
            format="%.4f"
        )

    brl_value = amount_usd * usd_brl

    c1, c2 = st.columns(2)

    c1.metric(
        "USD Value",
        f"US$ {amount_usd:,.2f}"
    )

    c2.metric(
        "BRL Equivalent",
        f"R$ {brl_value:,.2f}"
    )

    st.caption(
        "Rates are reference rates, not live trading quotes. "
        "Bank spreads, taxes and payment fees are not included."
    )


# =========================================================
# 4. OPPORTUNITY CALCULATOR
# =========================================================

elif page == "Opportunity Calculator":

    st.header("Opportunity Calculator")

    if fx_source_ok:

        st.caption(
            f"Automatic reference exchange rate: "
            f"R$ {usd_brl:,.4f} ({fx_date})"
        )

    else:

        st.warning(
            "Automatic exchange rate unavailable. "
            "Using manual fallback."
        )

        usd_brl = st.number_input(
            "USD / BRL exchange rate",
            min_value=0.0001,
            value=5.50,
            step=0.01,
            format="%.4f"
        )

    col1, col2 = st.columns(2)

    with col1:

        purchase = st.number_input(
            "Acquisition price (USD)",
            min_value=0.0,
            value=5000.0,
            step=100.0
        )

        expenses = st.number_input(
            "Additional costs (USD)",
            min_value=0.0,
            value=200.0,
            step=50.0
        )

    with col2:

        resale = st.number_input(
            "Expected resale price (USD)",
            min_value=0.0,
            value=6500.0,
            step=100.0
        )

        commission_pct = st.number_input(
            "Sales commission (%)",
            min_value=0.0,
            max_value=100.0,
            value=5.0,
            step=0.5
        )

    total_cost = purchase + expenses

    commission_value = (
        resale * commission_pct / 100
    )

    net_resale = resale - commission_value

    profit = net_resale - total_cost

    roi = (
        profit / total_cost * 100
        if total_cost > 0
        else 0.0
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
        f"**Commission:** US$ {commission_value:,.2f}"
    )

    st.write(
        f"**Net Resale Value:** US$ {net_resale:,.2f}"
    )

    st.write(
        f"**Total Cost (BRL):** R$ {total_cost * usd_brl:,.2f}"
    )

    st.write(
        f"**Estimated Profit (BRL):** R$ {profit * usd_brl:,.2f}"
    )

    st.write(
        f"**Net Resale Value (BRL):** R$ {net_resale * usd_brl:,.2f}"
    )

    if profit > 0:

        st.success(
            "Positive estimated profit."
        )

    elif profit < 0:

        st.error(
            "Estimated loss."
        )

    else:

        st.warning(
            "Break-even operation."
        )


# =========================================================
# 5. LIQUIDITY RANKING
# =========================================================

elif page == "Liquidity Ranking":

    st.header("Liquidity Ranking")

    st.caption(
        "Catalog coverage is not the same as verified market liquidity."
    )

    if csv_error:

        st.error(csv_error)

    elif not watches:

        st.info(
            "Add watch references to watches.csv to begin."
        )

    else:

        brand_counts = {}

        for watch in watches:

            brand = watch.get(
                "brand",
                "Unknown"
            ) or "Unknown"

            brand_counts[brand] = (
                brand_counts.get(brand, 0) + 1
            )

        ranking = sorted(
            brand_counts.items(),
            key=lambda item: item[1],
            reverse=True
        )

        st.subheader(
            "Catalog Representation by Brand"
        )

        st.dataframe(
            [
                {
                    "Rank": index,
                    "Brand": brand,
                    "Catalog References": count
                }
                for index, (brand, count)
                in enumerate(ranking, start=1)
            ],
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "A true liquidity ranking requires sales volume, "
            "average days to sell, completed transaction prices "
            "and listing turnover. Those fields are not currently "
            "present in watches.csv, so no market-liquidity score "
            "is being invented."
        )


# =========================================================
# 6. INTELLIGENCE REPORT
# =========================================================

elif page == "Intelligence Report":

    st.header("Intelligence Report")

    st.caption(
        "Current catalog and platform summary"
    )

    if csv_error:

        st.error(csv_error)

    else:

        total = len(watches)

        brands = sorted({
            w.get("brand", "")
            for w in watches
            if w.get("brand")
        })

        categories = sorted({
            w.get("category", "")
            for w in watches
            if w.get("category")
        })

        st.subheader(
            "Catalog Summary"
        )

        st.write(
            f"**Total references:** {total}"
        )

        st.write(
            f"**Brands represented:** {len(brands)}"
        )

        st.write(
            f"**Categories represented:** {len(categories)}"
        )

        st.write(
            "**Brands:** "
            + (", ".join(brands) if brands else "None")
        )

        st.write(
            "**Categories:** "
            + (", ".join(categories) if categories else "None")
        )

        st.divider()

        st.subheader(
            "Data Limitations"
        )

        st.write(
            "The current catalog is a reference database. "
            "Live market prices, completed sales, historical "
            "price series and verified liquidity indicators "
            "have not yet been connected."
        )

    st.divider()

    st.subheader(
        "Platform Status"
    )

    st.success(
        "JPS Intelligence Engine operational"
    )

    if fx_source_ok:

        st.write(
            f"**Currency feed:** Connected — {fx_date}"
        )

    else:

        st.write(
            "**Currency feed:** Temporarily unavailable"
        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "JPS WATCH INTELLIGENCE | VERSION 0.5"
)

st.caption(
    "Global Watch Market Analytics Platform"
)
