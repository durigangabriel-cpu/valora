
import streamlit as st

st.set_page_config(
    page_title="VALORA | Nexus",
    page_icon="💰",
    layout="wide"
)

# =========================================================
# FINANCIAL CALCULATIONS
# =========================================================

def pv_equal_payments(payment, n, monthly_rate):
    if n <= 0:
        return 0.0
    if abs(monthly_rate) < 1e-12:
        return payment * n
    return payment * (1 - (1 + monthly_rate) ** (-n)) / monthly_rate


def npv_installments(entry, payment, n, monthly_rate):
    return entry + pv_equal_payments(payment, n, monthly_rate)


def implicit_monthly_rate(cash_price, entry, payment, n):
    target = cash_price - entry

    if target <= 0 or n <= 0 or payment <= 0:
        return None

    lo, hi = -0.9999, 10.0

    def f(r):
        return pv_equal_payments(payment, n, r) - target

    flo, fhi = f(lo), f(hi)

    if flo * fhi > 0:
        return None

    for _ in range(200):
        mid = (lo + hi) / 2
        fm = f(mid)

        if abs(fm) < 1e-9:
            return mid

        if flo * fm <= 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm

    return (lo + hi) / 2


def money(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def percent(v):
    return f"{v * 100:.2f}%".replace(".", ",")


# =========================================================
# NEXUS / VALORA VISUAL STYLE
# =========================================================

st.markdown("""
<style>
:root {
    color-scheme: dark;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stHeader"] {
    background: #0B1713 !important;
    color: #EAF4EE !important;
}

.block-container {
    max-width: 1120px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #0D1D16 !important;
}

html, body, p, label, span, div, h1, h2, h3, h4 {
    color: inherit;
}

.valora-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 0.2rem;
}

.valora-logo {
    font-size: 2.2rem;
    font-weight: 850;
    letter-spacing: -1px;
    color: #F1F7F3 !important;
}

.valora-sub {
    color: #8DB5A3 !important;
    margin: 0 0 1.3rem 0;
}

.section-card {
    background: #10231A;
    border: 1px solid #1B4432;
    border-radius: 18px;
    padding: 1.2rem 1.35rem;
}

.recommend {
    background: #10291F;
    border: 1px solid #1C5A3F;
    border-radius: 16px;
    padding: 1.2rem 1.35rem;
    margin: 0.6rem 0 1rem;
}

.recommend small {
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #39B58B !important;
}

.recommend h3 {
    margin: 0.4rem 0;
    color: #F1F7F3 !important;
}

.brand-footer {
    text-align: center;
    color: #88A99A !important;
    font-size: 0.88rem;
    border-top: 1px solid #1B4432;
    padding-top: 1.2rem;
    margin-top: 2.2rem;
}

.brand-footer a {
    color: #21A77C !important;
    font-weight: 650;
    text-decoration: none;
}

/* Text */
[data-testid="stWidgetLabel"] p,
[data-testid="stMarkdownContainer"] p,
[data-testid="stCaptionContainer"] p {
    color: #D5E5DC !important;
}

/* Inputs */
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] div,
[data-testid="stRadio"] label {
    background: #12231A !important;
    color: #F1F7F3 !important;
}

[data-testid="stNumberInput"] button {
    background: #143426 !important;
    color: #36B58B !important;
    border-color: #24523C !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #10231A !important;
    border: 1px solid #1B4432 !important;
    border-radius: 14px !important;
    padding: 12px 14px !important;
}

[data-testid="stMetricLabel"] p {
    color: #9BBEAD !important;
}

[data-testid="stMetricValue"] div {
    color: #F1F7F3 !important;
}

/* Metric delta badges - Nexus readable style */
[data-testid="stMetricDelta"] {
    background-color: #10271F !important;
    border: 1px solid #1B6B50 !important;
    border-radius: 20px !important;
    padding: 4px 10px !important;
    opacity: 1 !important;
}

[data-testid="stMetricDelta"] *,
[data-testid="stMetricDelta"] span,
[data-testid="stMetricDelta"] p {
    color: #D8E9E1 !important;
    opacity: 1 !important;
}

[data-testid="stMetricDelta"] svg {
    fill: #19A878 !important;
}

/* Alerts */
[data-testid="stAlert"] {
    background: #11271D !important;
    border-color: #24523C !important;
    color: #CFE8D9 !important;
}

/* Expander */
[data-testid="stExpander"] {
    background: #10231A !important;
    border: 1px solid #1B4432 !important;
    border-radius: 12px !important;
}

/* Dividers */
hr {
    border-color: #1B4432 !important;
}

/* Nexus financial warning */
.valora-warning {
    background-color: #10271F;
    border: 1px solid #1B6B50;
    border-left: 4px solid #19A878;
    border-radius: 10px;
    padding: 16px 20px;
    color: #D8E9E1;
    font-size: 14px;
    line-height: 1.6;
}

.valora-warning strong {
    color: #19A878;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="valora-header">'
    '<span style="font-size:2.1rem">💰</span>'
    '<span class="valora-logo">VALORA</span>'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="valora-sub">Seu dinheiro. Sua melhor decisão.</p>',
    unsafe_allow_html=True
)

st.write(
    "Compare o custo real de pagar à vista ou parcelar — "
    "considerando o rendimento que seu dinheiro poderia gerar."
)


# =========================================================
# INPUTS
# =========================================================

profile = st.radio(
    "Perfil da análise",
    ["Pessoa Física (CPF)", "Empresa (CNPJ)"],
    horizontal=True
)

st.markdown("### Configure sua compra")

col1, col2, col3 = st.columns(3)

with col1:
    cash = st.number_input(
        "Preço à vista (R$)",
        min_value=0.0,
        value=2997.0,
        step=50.0
    )

    entry = st.number_input(
        "Entrada no parcelamento (R$)",
        min_value=0.0,
        value=0.0,
        step=50.0
    )

with col2:
    n = st.number_input(
        "Número de parcelas",
        min_value=1,
        max_value=360,
        value=12,
        step=1
    )

    installment = st.number_input(
        "Valor de cada parcela (R$)",
        min_value=0.0,
        value=275.0,
        step=5.0
    )

with col3:
    rate_pct = st.number_input(
        "Rendimento mensal estimado (%)",
        min_value=0.0,
        max_value=10.0,
        value=1.0,
        step=0.1,
        help="Use uma estimativa líquida, quando possível. "
             "Não é previsão ou garantia de rendimento."
    )

    st.caption(
        "Compare usando uma taxa realista para o dinheiro "
        "que permaneceria disponível."
    )

rate = rate_pct / 100


# =========================================================
# VALIDATION AND ANALYSIS
# =========================================================

if cash <= 0:
    st.warning("Informe um preço à vista maior que zero.")

elif installment <= 0:
    st.warning("Informe um valor de parcela maior que zero.")

elif entry > cash:
    st.warning(
        "A entrada não pode ser maior que o preço à vista "
        "para esta comparação."
    )

else:
    nominal = entry + installment * n
    pv = npv_installments(entry, installment, int(n), rate)
    diff = abs(cash - pv)

    irr = implicit_monthly_rate(
        cash,
        entry,
        installment,
        int(n)
    )

    if cash < pv:
        winner = "À VISTA"
        rationale = (
            f"Pagamento à vista tem custo estimado "
            f"{money(diff)} menor em valor presente."
        )

    elif pv < cash:
        winner = "PARCELAR"
        rationale = (
            f"Parcelar tem custo estimado "
            f"{money(diff)} menor em valor presente."
        )

    else:
        winner = "FINANCEIRAMENTE EQUIVALENTE"
        rationale = (
            "As duas alternativas são equivalentes "
            "em valor presente nesta simulação."
        )


    # =====================================================
    # RESULT
    # =====================================================

    st.markdown("## Resultado da análise")

    st.markdown(
        f"""
        <div class="recommend">
            <small>RECOMENDAÇÃO VALORA</small>
            <h3>{winner}</h3>
            <div>{rationale}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


    # =====================================================
    # MAIN METRICS
    # =====================================================

    a, b, c = st.columns(3)

    with a:
        st.metric(
            "Preço à vista",
            money(cash)
        )

    with b:
        st.metric(
            "Total nominal parcelado",
            money(nominal),
            delta=f"Diferença nominal: {money(nominal-cash)}",
            delta_color="off"
        )

    with c:
        st.metric(
            "Valor presente do parcelamento",
            money(pv),
            delta=f"Diferença vs. à vista: {money(pv-cash)}",
            delta_color="off"
        )


    # =====================================================
    # FINANCIAL COMPARISON
    # =====================================================

    st.markdown("### Comparação financeira")

    left, right = st.columns(2)

    with left:
        st.markdown("**À vista**")
        st.metric(
            "Custo financeiro",
            money(cash)
        )
        st.caption("Pagamento imediato, sem parcelas futuras.")

    with right:
        st.markdown("**Parcelado**")
        st.metric(
            "Custo em valor presente",
            money(pv)
        )
        st.caption(
            f"Entrada de {money(entry)} + {int(n)} parcelas "
            f"de {money(installment)}, descontadas a "
            f"{rate_pct:.2f}% ao mês."
        )


    # =====================================================
    # IMPLIED INTEREST RATE
    # =====================================================

    if irr is not None:
        st.markdown("### Taxa implícita do parcelamento")

        x, y = st.columns(2)

        x.metric(
            "Taxa mensal implícita",
            percent(irr)
        )

        if irr > -1:
            y.metric(
                "Taxa anual efetiva",
                percent((1 + irr) ** 12 - 1)
            )

        st.caption(
            "Taxa que iguala o valor presente do parcelamento "
            "ao preço à vista, considerando a entrada."
        )


    # =====================================================
    # CONCLUSION
    # =====================================================

    st.markdown("### Conclusão")

    st.write(f"**{winner.capitalize()}** — {rationale}")


    # =====================================================
    # PERSON / COMPANY DISCLAIMER
    # =====================================================

    if profile.startswith("Pessoa Física"):
        st.markdown("""
        <div class="valora-warning">
            <strong>⚠️ Atenção</strong><br>
            A recomendação matemática não substitui a avaliação
            do seu orçamento. Não comprometa sua reserva de
            emergência ou despesas essenciais.
        </div>
        """, unsafe_allow_html=True)

    else:
        st.info(
            "Simulação empresarial simplificada. Avalie caixa, "
            "custo de capital, tributos, benefícios fiscais, "
            "restrições, riscos de fornecedor e efeitos contábeis "
            "antes da decisão."
        )


    # =====================================================
    # METHODOLOGY
    # =====================================================

    with st.expander("Entenda a metodologia e as premissas"):
        st.write(
            "Cada parcela futura é descontada pela taxa mensal "
            "informada e somada à entrada. O valor presente é "
            "comparado ao preço à vista. Premissas: parcelas iguais, "
            "pagamentos mensais, primeira parcela em um mês, "
            "taxa constante e sem custos adicionais. "
            "É uma estimativa educacional, não aconselhamento financeiro."
        )


# =========================================================
# FOOTER / NEXUS BRANDING
# =========================================================

st.markdown(
    """
    <div class="brand-footer">
        VALORA · MVP — Simulação educacional<br>
        Aplicativo desenvolvido por
        <a href="https://nexusconsultoriaempresarial.com/"
           target="_blank">
           Nexus Consultoria Empresarial
        </a>.
    </div>
    """,
    unsafe_allow_html=True
)
