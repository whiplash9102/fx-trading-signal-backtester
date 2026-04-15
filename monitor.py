import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import yfinance as yf

st.set_page_config(page_title="FX Market Monitor", layout="wide")
st.title("FX Market Monitor — Cross-Asset Drivers")


# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def load_data():
    fx = pd.read_csv("data/fx_prices.csv", index_col=0, parse_dates=True)
    rts = pd.read_csv("data/rates_daily.csv", index_col=0, parse_dates=True)
    vix = yf.download(
        "^VIX", start=fx.index[0], end=fx.index[-1], progress=False, auto_adjust=True
    )["Close"].squeeze()
    vix = vix.reindex(fx.index).ffill()
    return fx, rts, vix


fx_df, rates_df, vix = load_data()

# ── Sidebar controls ──────────────────────────────────────────────────────────
st.sidebar.header("Controls")
date_min, date_max = fx_df.index[0].date(), fx_df.index[-1].date()
start, end = st.sidebar.date_input(
    "Date range", value=(date_min, date_max), min_value=date_min, max_value=date_max
)
roll_win = st.sidebar.slider("Rolling correlation window (days)", 30, 252, 90, step=10)

# Slice all series to selected range
mask = (fx_df.index.date >= start) & (fx_df.index.date <= end)
fx = fx_df.loc[mask]
rts = rates_df.loc[mask]
vix_s = vix.loc[mask]

# ── Chart 1: Rate spread (Fed − ECB) vs EUR/USD ───────────────────────────────
st.subheader("Chart 1 — Fed vs ECB Rate Spread → EUR/USD")

spread = rts["USD_rate"] - rts["EUR_rate"]
eurusd = fx["EURUSD"]

fig1 = make_subplots(specs=[[{"secondary_y": True}]])
fig1.add_trace(
    go.Scatter(
        x=spread.index,
        y=spread,
        name="Fed − ECB spread (pp)",
        line=dict(color="#ef5350", width=1.5),
    ),
    secondary_y=False,
)
fig1.add_trace(
    go.Scatter(
        x=eurusd.index, y=eurusd, name="EUR/USD", line=dict(color="#42a5f5", width=1.5)
    ),
    secondary_y=True,
)
fig1.add_hline(
    y=0, line_dash="dash", line_color="gray", line_width=0.8, secondary_y=False
)
fig1.update_layout(
    height=380,
    hovermode="x unified",
    legend=dict(x=0.01, y=0.99),
    margin=dict(l=0, r=0, t=30, b=0),
)
fig1.update_yaxes(title_text="Rate spread (pp)", secondary_y=False, showgrid=True)
fig1.update_yaxes(title_text="EUR/USD price", secondary_y=True, showgrid=False)
st.plotly_chart(fig1, use_container_width=True)

col1, col2, col3 = st.columns(3)
corr1 = spread.corr(eurusd)
col1.metric("Spread vs EUR/USD corr", f"{corr1:.3f}")
col2.metric("Current spread (pp)", f"{spread.iloc[-1]:.2f}")
col3.metric("EUR/USD last", f"{eurusd.iloc[-1]:.4f}")

st.divider()

# ── Chart 2: VIX → USD/TRY, USD/BRL (risk-off) ───────────────────────────────
st.subheader("Chart 2 — VIX → USD/TRY & USD/BRL (Risk-Off Indicator)")

try_s = fx["USDTRY"]
brl_s = fx["USDBRL"]

fig2 = make_subplots(specs=[[{"secondary_y": True}]])
fig2.add_trace(
    go.Scatter(
        x=vix_s.index,
        y=vix_s,
        name="VIX",
        line=dict(color="#ffa726", width=1.5),
        fill="tozeroy",
        fillcolor="rgba(255,167,38,0.15)",
    ),
    secondary_y=False,
)
fig2.add_trace(
    go.Scatter(
        x=try_s.index, y=try_s, name="USD/TRY", line=dict(color="#ab47bc", width=1.5)
    ),
    secondary_y=True,
)
fig2.add_trace(
    go.Scatter(
        x=brl_s.index, y=brl_s, name="USD/BRL", line=dict(color="#26a69a", width=1.5)
    ),
    secondary_y=True,
)
# Risk-off threshold
fig2.add_hline(
    y=30,
    line_dash="dot",
    line_color="#ef5350",
    line_width=1,
    annotation_text="VIX 30 — risk-off",
    annotation_position="top left",
    secondary_y=False,
)
fig2.update_layout(
    height=380,
    hovermode="x unified",
    legend=dict(x=0.01, y=0.99),
    margin=dict(l=0, r=0, t=30, b=0),
)
fig2.update_yaxes(title_text="VIX", secondary_y=False, showgrid=True)
fig2.update_yaxes(title_text="USD/TRY & USD/BRL", secondary_y=True, showgrid=False)
st.plotly_chart(fig2, use_container_width=True)

col4, col5, col6 = st.columns(3)
col4.metric("VIX last", f"{vix_s.iloc[-1]:.1f}")
col5.metric("VIX vs USD/TRY corr", f"{vix_s.corr(try_s):.3f}")
col6.metric("VIX vs USD/BRL corr", f"{vix_s.corr(brl_s):.3f}")

st.divider()

# ── Chart 3: Rolling pairwise correlation ─────────────────────────────────────
st.subheader(f"Chart 3 — Rolling {roll_win}d Pairwise Correlation")

pairs = st.multiselect(
    "Select pairs", options=list(fx.columns), default=["EURUSD", "USDJPY", "GBPUSD"]
)

if len(pairs) >= 2:
    returns = fx[pairs].pct_change().dropna()
    pair_combos = [(a, b) for i, a in enumerate(pairs) for b in pairs[i + 1 :]]

    fig3 = go.Figure()
    colors = ["#42a5f5", "#ef5350", "#66bb6a", "#ffa726", "#ab47bc", "#26a69a"]
    for (a, b), color in zip(pair_combos, colors):
        roll_corr = returns[a].rolling(roll_win).corr(returns[b])
        fig3.add_trace(
            go.Scatter(
                x=roll_corr.index,
                y=roll_corr,
                name=f"{a} / {b}",
                line=dict(width=1.5, color=color),
            )
        )

    fig3.add_hline(y=0, line_dash="dash", line_color="gray", line_width=0.8)
    fig3.add_hline(
        y=0.7,
        line_dash="dot",
        line_color="#ef5350",
        line_width=0.8,
        annotation_text="High correlation (0.7)",
    )
    fig3.add_hline(
        y=-0.7,
        line_dash="dot",
        line_color="#42a5f5",
        line_width=0.8,
        annotation_text="High inverse (−0.7)",
    )
    fig3.update_layout(
        height=400,
        hovermode="x unified",
        yaxis_range=[-1, 1],
        yaxis_title="Pearson correlation",
        legend=dict(x=0.01, y=0.99),
        margin=dict(l=0, r=0, t=30, b=0),
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Current snapshot table
    snap = returns.corr().round(3)
    st.caption("Current full-period correlation matrix")
    st.dataframe(snap.style.background_gradient(cmap="RdYlGn", vmin=-1, vmax=1))
else:
    st.info("Select at least 2 pairs.")
