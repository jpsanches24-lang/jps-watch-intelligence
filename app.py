
import streamlit as st

st.set_page_config(
    page_title="JPS WATCH INTELLIGENCE",
    page_icon="⌚",
    layout="wide"
)

st.title("⌚ JPS WATCH INTELLIGENCE")
st.caption("GLOBAL WATCH MARKET ANALYTICS")

st.divider()

st.subheader("Watch Market Scanner")

watches = {
    "Rolex Submariner 124060": 9000,
    "Rolex Daytona 126500": 28000,
    "Omega Speedmaster 310.30": 6500,
    "Tudor Black Bay 58": 3000,
    "Cartier Santos WSSA0029": 6500,
    "Grand Seiko SBGA211": 4500
}

model = st.selectbox(
    "Selecione o relógio",
    list(watches.keys())
)

st.metric(
    "Preço de referência ilustrativo",
    f"US$ {watches[model]:,.2f}"
)

st.caption(
    "Valores demonstrativos. Não representam cotações reais."
)

st.divider()

st.subheader("Opportunity Calculator")

col1, col2 = st.columns(2)

with col1:
    purchase = st.number_input(
        "Preço de aquisição (USD)",
        min_value=0.0,
        value=5000.0
    )

    expenses = st.number_input(
        "Custos adicionais (USD)",
        min_value=0.0,
        value=300.0
    )

with col2:
    resale = st.number_input(
        "Preço esperado de venda (USD)",
        min_value=0.0,
        value=6500.0
    )

    commission = st.number_input(
        "Comissões e despesas de venda (USD)",
        min_value=0.0,
        value=100.0
    )

total_cost = purchase + expenses
profit = resale - commission - total_cost

if total_cost > 0:
    margin = (profit / total_cost) * 100
else:
    margin = 0

st.divider()
st.subheader("Investment Analysis")

a, b, c = st.columns(3)

a.metric("Custo total", f"US$ {total_cost:,.2f}")
b.metric("Lucro estimado", f"US$ {profit:,.2f}")
c.metric("Retorno sobre custo", f"{margin:.2f}%")

if profit > 0:
    st.success("Oportunidade com lucro estimado positivo.")
elif profit < 0:
    st.error("Operação com prejuízo estimado.")
else:
    st.warning("Operação sem lucro.")

st.divider()

st.subheader("JPS Intelligence")

st.write(
    "Nossa plataforma está em desenvolvimento. "
    "Os próximos módulos incluirão histórico de preços, "
    "análise de referências, liquidez e inteligência de mercado."
)

st.caption("JPS WATCH INTELLIGENCE | VERSION 0.1")
