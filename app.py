
import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from collections import Counter

import streamlit as st

# =========================================================
# JPS WATCH INTELLIGENCE | VERSION 1.0
# Supabase Data Engine
# =========================================================

st.set_page_config(
    page_title="JPS WATCH INTELLIGENCE",
    page_icon="⌚",
    layout="wide"
)

SUPABASE_URL = "https://cmhirlkslsgcwqfqpbxv.supabase.co"
API_URL = "https://api.frankfurter.dev/v2/rate/usd/brl"


# =========================================================
# SUPABASE CONNECTION
# =========================================================

def get_supabase_key():
    try:
        return st.secrets["SUPABASE_SERVICE_ROLE_KEY"]
    except Exception:
        return None


def supabase_get(table, params=None):
    key = get_supabase_key()

    if not key:
        raise RuntimeError(
            "SUPABASE_SERVICE_ROLE_KEY não configurada "
            "nos Secrets do Streamlit."
        )

    query = urllib.parse.urlencode(params or {}, doseq=True)
    url = f"{SUPABASE_URL}/rest/v1/{table}"

    if query:
        url += "?" + query

    request = urllib.request.Request(
        url,
        headers={
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


@st.cache_data(ttl=300)
def load_database():

    watches = supabase_get(
        "watches",
        {
            "select": "*",
            "order": "brand.asc,reference.asc",
            "limit": "2000"
        }
    )

    listings = supabase_get(
        "market_listings",
        {
            "select": "*",
            "order": "observed_at.desc",
            "limit": "5000"
        }
    )

    history = supabase_get(
        "price_history",
        {
            "select": "*",
            "order": "recorded_at.desc",
            "limit": "10000"
        }
    )

    return watches, listings, history


# =========================================================
# CURRENCY ENGINE
# =========================================================

@st.cache_data(ttl=3600)
def get_usd_brl_rate():

    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "JPS-Watch-Intelligence/1.0"}
    )

    with urllib.request.urlopen(request, timeout=12) as response:
        payload = json.loads(response.read().decode("utf-8"))

    rate = float(payload["rate"])

    if rate <= 0:
        raise ValueError("Invalid exchange rate.")

    return rate, str(payload["date"])


# =========================================================
# LOAD DATA
# =========================================================

try:
    watches, listings, history = load_database()
    db_ok = True
    db_error = None

except Exception as error:
    watches, listings, history = [], [], []
    db_ok = False
    db_error = str(error)

try:
    usd_brl, fx_date = get_usd_brl_rate()
    fx_ok = True
    fx_error = None

except Exception as error:
    usd_brl = 5.50
    fx_date = None
    fx_ok = False
    fx_error = str(error)


watch_map = {
    w["id"]: w
    for w in watches
    if w.get("id")
}

listings_by_watch = {}

for listing in listings:
    watch_id = listing.get("watch_id")
    if watch_id:
        listings_by_watch.setdefault(watch_id, []).append(listing)


history_by_watch = {}

for record in history:
    watch_id = record.get("watch_id")
    if watch_id:
        history_by_watch.setdefault(watch_id, []).append(record)


def money(value, currency="USD"):
    try:
        value = float(value)
        return f"{currency} {value:,.2f}"
    except (ValueError, TypeError):
        return "—"


def watch_label(watch):
    return (
        f'{watch.get("brand", "")} | '
        f'{watch.get("model", "")} | '
        f'{watch.get("reference", "")}'
    )


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("⌚ JPS WATCH INTELLIGENCE")
st.sidebar.caption("GLOBAL WATCH MARKET ANALYTICS")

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

if fx_ok:
    st.sidebar.metric("USD / BRL", f"R$ {usd_brl:,.4f}")
    st.sidebar.caption(f"Reference date: {fx_date}")
else:
    st.sidebar.warning("Automatic FX unavailable")
    st.sidebar.caption("Temporary fallback: R$ 5.50")

if db_ok:
    st.sidebar.success("Supabase connected")
else:
    st.sidebar.error("Supabase connection error")

st.sidebar.caption("JPS WATCH INTELLIGENCE | VERSION 1.0")


# =========================================================
# HEADER
# =========================================================

st.title("⌚ JPS WATCH INTELLIGENCE")
st.caption("GLOBAL WATCH MARKET ANALYTICS")
st.divider()

if not db_ok:
    st.error("Não foi possível carregar o banco Supabase.")
    st.code(db_error)
    st.stop()


# =========================================================
# 1. DASHBOARD
# =========================================================

if page == "Dashboard":

    st.header("Global Market Overview")

    total_watches = len(watches)
    total_brands = len({
        w.get("brand") for w in watches if w.get("brand")
    })
    total_listings = len(listings)
    active_listings = sum(
        1 for x in listings
        if str(x.get("status", "")).lower() == "active"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Watch References", total_watches)
    c2.metric("Brands", total_brands)
    c3.metric("Market Listings", total_listings)
    c4.metric("Active Listings", active_listings)

    st.divider()

    st.subheader("Catalog Coverage")

    brand_counts = Counter(
        w.get("brand", "Unknown") for w in watches
    )

    if brand_counts:
        st.bar_chart(
            {
                "Brand": list(brand_counts.keys()),
                "References": list(brand_counts.values())
            },
            x="Brand",
            y="References"
        )

    st.divider()

    st.subheader("Market Data")

    if listings:
        currency_counts = Counter(
            x.get("currency", "Unknown") for x in listings
        )

        st.write("Listings by currency")
        st.dataframe(
            [
                {"Currency": k, "Listings": v}
                for k, v in currency_counts.items()
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No market listings available.")

    st.caption(
        "Listing prices represent asking prices, "
        "not confirmed transaction prices."
    )


# =========================================================
# 2. WATCH MARKET SCANNER
# =========================================================

elif page == "Watch Market Scanner":

    st.header("Watch Market Scanner")

    search = st.text_input("Search brand, model or reference")

    brands = sorted({
        w.get("brand", "") for w in watches if w.get("brand")
    })

    categories = sorted({
        w.get("category", "")
        for w in watches if w.get("category")
    })

    c1, c2 = st.columns(2)

    with c1:
        brand_filter = st.selectbox("Brand", ["All"] + brands)

    with c2:
        category_filter = st.selectbox(
            "Category", ["All"] + categories
        )

    query = search.strip().lower()
    filtered = []

    for watch in watches:

        searchable = " ".join([
            str(watch.get("brand", "")),
            str(watch.get("model", "")),
            str(watch.get("reference", ""))
        ]).lower()

        if query and query not in searchable:
            continue

        if brand_filter != "All" and watch.get("brand") != brand_filter:
            continue

        if (
            category_filter != "All"
            and watch.get("category") != category_filter
        ):
            continue

        filtered.append(watch)

    st.metric("Matching Watches", len(filtered))

    if filtered:

        st.dataframe(
            [
                {
                    "Brand": w.get("brand"),
                    "Model": w.get("model"),
                    "Reference": w.get("reference"),
                    "Category": w.get("category"),
                    "Movement": w.get("movement"),
                    "Year": w.get("release_year"),
                    "Data Status": w.get("data_status")
                }
                for w in filtered
            ],
            use_container_width=True,
            hide_index=True
        )

        selected = st.selectbox(
            "Select watch profile",
            filtered,
            format_func=watch_label
        )

        st.divider()
        st.subheader("Watch Profile")

        a, b, c = st.columns(3)

        a.metric("Brand", selected.get("brand", "—"))
        b.metric("Reference", selected.get("reference", "—"))
        c.metric("Category", selected.get("category", "—"))

        st.write("**Model:**", selected.get("model", "—"))
        st.write("**Movement:**", selected.get("movement") or "Not informed")
        st.write("**Release year:**", selected.get("release_year") or "Not informed")
        st.write("**Data status:**", selected.get("data_status", "—"))

        st.divider()
        st.subheader("Market Listings")

        watch_listings = listings_by_watch.get(selected["id"], [])

        if watch_listings:

            rows = []

            for item in watch_listings:
                rows.append({
                    "Source": item.get("source"),
                    "Seller": item.get("seller"),
                    "Condition": item.get("condition"),
                    "Price": money(
                        item.get("asking_price"),
                        item.get("currency", "USD")
                    ),
                    "Location": item.get("location"),
                    "Status": item.get("status"),
                    "Listing URL": item.get("listing_url")
                })

            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Listing URL": st.column_config.LinkColumn(
                        "Original Listing"
                    )
                }
            )

            prices = []

            for item in watch_listings:
                if (
                    item.get("asking_price") is not None
                    and item.get("currency") == "USD"
                ):
                    prices.append(float(item["asking_price"]))

            if prices:
                p1, p2, p3 = st.columns(3)
                p1.metric("Lowest USD Asking", money(min(prices)))
                p2.metric("Highest USD Asking", money(max(prices)))
                p3.metric(
                    "Average USD Asking",
                    money(sum(prices) / len(prices))
                )

        else:
            st.info("No listings for this reference.")

        st.divider()
        st.subheader("Price History")

        watch_history = history_by_watch.get(selected["id"], [])

        if watch_history:

            st.dataframe(
                [
                    {
                        "Date": x.get("recorded_at"),
                        "Price": money(
                            x.get("price"),
                            x.get("currency", "USD")
                        ),
                        "Price Type": x.get("price_type"),
                        "Source": x.get("source")
                    }
                    for x in watch_history
                ],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No price history available.")

    else:
        st.info("No watches match the selected filters.")


# =========================================================
# 3. CURRENCY INTELLIGENCE
# =========================================================

elif page == "Currency Intelligence":

    st.header("Currency Intelligence")
    st.subheader("USD / BRL Exchange Rate")

    if fx_ok:
        st.success("Automatic exchange-rate feed connected.")
        st.metric("USD / BRL", f"R$ {usd_brl:,.4f}")
        st.caption(f"Reference date: {fx_date} | Frankfurter API")
    else:
        st.error("Automatic exchange rate unavailable.")
        st.caption(fx_error)

    if st.button("Refresh exchange rate"):
        get_usd_brl_rate.clear()
        st.rerun()

    st.divider()
    st.subheader("Currency Converter")

    amount_usd = st.number_input(
        "Amount in USD",
        min_value=0.0,
        value=1000.0,
        step=100.0
    )

    if not fx_ok:
        usd_brl = st.number_input(
            "Manual USD / BRL rate",
            min_value=0.0001,
            value=5.50,
            step=0.01
        )

    brl_value = amount_usd * usd_brl

    a, b = st.columns(2)
    a.metric("USD Value", money(amount_usd))
    b.metric("BRL Equivalent", money(brl_value, "BRL"))

    st.caption(
        "Reference rate only. Bank spreads, taxes and fees excluded."
    )


# =========================================================
# 4. OPPORTUNITY CALCULATOR
# =========================================================

elif page == "Opportunity Calculator":

    st.header("Opportunity Calculator")

    if fx_ok:
        st.caption(f"USD / BRL: R$ {usd_brl:,.4f} | {fx_date}")
    else:
        usd_brl = st.number_input(
            "USD / BRL exchange rate",
            min_value=0.0001,
            value=5.50
        )

    a, b = st.columns(2)

    with a:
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

    with b:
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
    commission = resale * commission_pct / 100
    net_resale = resale - commission
    profit = net_resale - total_cost

    roi = profit / total_cost * 100 if total_cost else 0

    st.divider()
    st.subheader("Investment Analysis")

    x, y, z = st.columns(3)

    x.metric("Total Cost", money(total_cost))
    y.metric("Estimated Profit", money(profit))
    z.metric("Return on Cost", f"{roi:.2f}%")

    st.write("**Commission:**", money(commission))
    st.write("**Net Resale:**", money(net_resale))
    st.write("**Total Cost BRL:**", money(total_cost * usd_brl, "BRL"))
    st.write("**Estimated Profit BRL:**", money(profit * usd_brl, "BRL"))

    if profit > 0:
        st.success("Positive estimated profit.")
    elif profit < 0:
        st.error("Estimated loss.")
    else:
        st.warning("Break-even operation.")


# =========================================================
# 5. LIQUIDITY RANKING
# =========================================================

elif page == "Liquidity Ranking":

    st.header("Liquidity Ranking")

    st.info(
        "This module currently measures listing coverage, "
        "not actual liquidity or sales velocity."
    )

    ranking = []

    for watch in watches:

        count = len(listings_by_watch.get(watch["id"], []))

        ranking.append({
            "Brand": watch.get("brand"),
            "Model": watch.get("model"),
            "Reference": watch.get("reference"),
            "Active Listings": count
        })

    ranking.sort(
        key=lambda x: x["Active Listings"],
        reverse=True
    )

    st.subheader("Market Listing Coverage")

    st.dataframe(
        ranking,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "A true liquidity score requires completed sales, "
        "turnover and days-to-sell data."
    )


# =========================================================
# 6. INTELLIGENCE REPORT
# =========================================================

elif page == "Intelligence Report":

    st.header("Intelligence Report")

    total = len(watches)
    total_listings = len(listings)
    total_history = len(history)

    brands = sorted({
        w.get("brand") for w in watches if w.get("brand")
    })

    categories = sorted({
        w.get("category") for w in watches if w.get("category")
    })

    a, b, c = st.columns(3)

    a.metric("Watch References", total)
    b.metric("Market Listings", total_listings)
    c.metric("Price History Records", total_history)

    st.divider()

    st.subheader("Catalog Summary")

    st.write(f"**Brands represented:** {len(brands)}")
    st.write(f"**Categories represented:** {len(categories)}")
    st.write("**Brands:**", ", ".join(brands))

    st.divider()

    st.subheader("Data Quality")

    missing_movement = sum(
        1 for w in watches if not w.get("movement")
    )

    missing_year = sum(
        1 for w in watches if not w.get("release_year")
    )

    st.write(f"References without movement: {missing_movement}")
    st.write(f"References without release year: {missing_year}")

    st.divider()

    st.subheader("Platform Status")

    st.success("Supabase connected")
    st.write(f"**Database:** {SUPABASE_URL}")
    st.write(f"**Currency feed:** {'Connected' if fx_ok else 'Unavailable'}")


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption("JPS WATCH INTELLIGENCE | VERSION 1.0")
st.caption("Global Watch Market Analytics Platform")
