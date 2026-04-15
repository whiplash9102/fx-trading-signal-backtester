"""
Generate FX Backtester Professional Report
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ──────────────────────────────────────────────────────────────────────────────
# Page margins
# ──────────────────────────────────────────────────────────────────────────────
section = doc.sections[0]
section.top_margin    = Cm(2.5)
section.bottom_margin = Cm(2.5)
section.left_margin   = Cm(3.0)
section.right_margin  = Cm(2.5)

# ──────────────────────────────────────────────────────────────────────────────
# Helper: set font
# ──────────────────────────────────────────────────────────────────────────────
def style_run(run, size=11, bold=False, italic=False,
              color=None, font_name="Calibri"):
    run.font.name      = font_name
    run.font.size      = Pt(size)
    run.bold           = bold
    run.italic         = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_para(text, style="Normal", align=WD_ALIGN_PARAGRAPH.LEFT,
             size=11, bold=False, italic=False, color=None,
             space_before=0, space_after=6, font_name="Calibri"):
    p = doc.add_paragraph(style=style)
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    run = p.add_run(text)
    style_run(run, size=size, bold=bold, italic=italic,
              color=color, font_name=font_name)
    return p

def add_heading(text, level=1):
    """Custom heading without default Word style quirks."""
    sizes  = {1: 18, 2: 14, 3: 12}
    colors = {1: (26, 60, 103), 2: (26, 60, 103), 3: (50, 50, 50)}
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text)
    style_run(run, size=sizes.get(level, 12), bold=True,
              color=colors.get(level, (0, 0, 0)))
    return p

def shade_row(row, hex_color="D6E4F0"):
    """Apply background shading to an entire table row."""
    for cell in row.cells:
        tc   = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd  = OxmlElement("w:shd")
        shd.set(qn("w:val"),   "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"),  hex_color)
        tcPr.append(shd)

def set_cell_border(cell, **kwargs):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag  = OxmlElement(f"w:{edge}")
        opts = kwargs.get(edge, {})
        tag.set(qn("w:val"),   opts.get("val",   "single"))
        tag.set(qn("w:sz"),    opts.get("sz",    "4"))
        tag.set(qn("w:space"), opts.get("space", "0"))
        tag.set(qn("w:color"), opts.get("color", "AAAAAA"))
        tcBorders.append(tag)
    tcPr.append(tcBorders)

def make_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style     = "Table Grid"

    # Header row
    hrow = table.rows[0]
    shade_row(hrow, "1A3C67")
    for i, h in enumerate(headers):
        cell = hrow.cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        style_run(run, size=9, bold=True, color=(255, 255, 255))
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        fill = "F0F5FB" if r_idx % 2 == 0 else "FFFFFF"
        shade_row(row, fill)
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            style_run(run, size=9)
            cell.paragraphs[0].alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0
                else WD_ALIGN_PARAGRAPH.LEFT
            )

    # Column widths
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)

    return table

# ══════════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ══════════════════════════════════════════════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()

add_para("QUANTITATIVE RESEARCH REPORT",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=22, bold=True,
         color=(26, 60, 103), space_after=6)

add_para("FX Multi-Strategy Backtesting Framework",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=16, bold=False,
         color=(60, 80, 120), space_after=4)

add_para("Period: January 2020 to April 2026",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=11, italic=True,
         color=(100, 100, 100), space_after=2)

add_para("Prepared by: Quantitative Research Desk",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=11,
         color=(100, 100, 100), space_after=2)

add_para("Date: April 2026",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=11,
         color=(100, 100, 100), space_after=40)

# horizontal rule via a paragraph border
p_rule = doc.add_paragraph()
p_rule.paragraph_format.space_before = Pt(0)
p_rule.paragraph_format.space_after  = Pt(0)
pPr = p_rule._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"),   "single")
bottom.set(qn("w:sz"),    "6")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), "1A3C67")
pBdr.append(bottom)
pPr.append(pBdr)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 1. EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
add_heading("1. Executive Summary", 1)

intro = (
    "This report presents a systematic evaluation of three quantitative trading strategies "
    "applied across three major FX currency pairs over a six-year period from January 2020 to "
    "April 2026. The backtest was conducted using a realistic cost framework that accounts for "
    "bid-ask spreads, market impact slippage, and overnight funding costs derived from actual "
    "central bank policy rates sourced from the Federal Reserve Economic Data (FRED) database. "
    "The analysis covers EUR/USD, USD/JPY, and GBP/USD, representing some of the most liquid "
    "and institutionally traded pairs in the global FX market."
)
add_para(intro, space_after=10)

add_para("Key Findings", size=11, bold=True, space_after=4)

bullets = [
    ("Trend-following showed selective viability.",
     "The moving average crossover strategy produced a positive Sharpe ratio on GBP/USD (+0.14) "
     "and improved substantially to +0.63 on USD/JPY after parameter optimisation, suggesting that "
     "trend persistence exists in specific pairs but requires calibration to local market dynamics."),
    ("Carry trade strategies delivered poor risk-adjusted returns across all pairs.",
     "All three carry trade implementations recorded negative Sharpe ratios ranging from -0.40 to "
     "-0.73, with maximum drawdowns exceeding 20%. This reflects the well-documented carry trade "
     "crash risk during risk-off periods, particularly acute in 2020 and late 2022."),
    ("Mean reversion via RSI offered lower drawdowns but failed on an absolute return basis.",
     "RSI-based strategies consistently produced the smallest drawdowns (as low as -5.4% on EUR/USD) "
     "but could not overcome the elevated risk-free rate environment from 2022 onward, resulting in "
     "universally negative Sharpe ratios once the 4% to 5% USD overnight rate was properly benchmarked."),
]

for title, body in bullets:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent   = Cm(0.6)
    p.paragraph_format.space_before  = Pt(2)
    p.paragraph_format.space_after   = Pt(6)
    r1 = p.add_run(title + "  ")
    style_run(r1, size=11, bold=True, color=(26, 60, 103))
    r2 = p.add_run(body)
    style_run(r2, size=11)

# ══════════════════════════════════════════════════════════════════════════════
# 2. STRATEGY DESCRIPTION
# ══════════════════════════════════════════════════════════════════════════════
add_heading("2. Strategy Description", 1)

add_para(
    "Each strategy is implemented as a systematic signal generator that produces a discrete "
    "directional view: +1 (long), 0 (flat), or -1 (short). To eliminate any look-ahead bias, "
    "all signals are lagged by exactly one trading day before being applied to price returns. "
    "The three strategies cover distinct return premia that are widely documented in academic "
    "and practitioner FX literature: momentum, mean reversion, and carry.",
    space_after=10
)

# 2.1
add_heading("2.1  Moving Average Crossover (Trend Following)", 2)
add_para(
    "The moving average crossover strategy belongs to the family of time-series momentum models. "
    "It generates a long signal when a short-period simple moving average (default: 20-day) crosses "
    "above a longer-period moving average (default: 50-day), and a short signal in the reverse case. "
    "The underlying premise is that exchange rate trends, once established, tend to persist due to "
    "the gradual repositioning of institutional flows, central bank intervention hesitancy, and "
    "momentum chasing by systematic funds. "
    "The lookback parameters were subject to a full grid search across fast periods from 5 to 40 days "
    "and slow periods from 20 to 100 days, as discussed in Section 5.",
    space_after=8
)

# 2.2
add_heading("2.2  RSI Mean Reversion", 2)
add_para(
    "The RSI strategy exploits short-term price overextension using the Relative Strength Index "
    "(14-day period) with classic Wilder-style exponentially weighted gain-loss smoothing. A long "
    "signal is triggered when RSI falls below 30, indicating an oversold condition, and a short "
    "signal when RSI exceeds 70, indicating overbought territory. Positions return to flat once "
    "the RSI crosses back through the neutral zone. "
    "This approach is theoretically grounded in the microstructure argument that short-term price "
    "moves driven by order imbalances tend to partially reverse as liquidity providers reload. "
    "However, it is known to struggle in trending environments where RSI can remain at extreme "
    "levels for extended periods.",
    space_after=8
)

# 2.3
add_heading("2.3  Carry Trade", 2)
add_para(
    "The carry trade strategy takes a directional FX position based on the interest rate differential "
    "between the two currencies in a pair. When the foreign interest rate exceeds the USD rate by more "
    "than 0.5 percentage points, the model goes long the foreign currency to capture the yield pickup. "
    "The reverse applies when USD rates dominate. The interest rate data is sourced directly from FRED: "
    "FEDFUNDS for USD, ECBDFR for EUR, and the 10-year JGB proxy for JPY. "
    "Carry trades are exposed to sudden reversal risk, particularly during periods of financial stress "
    "when investors unwind leveraged positions rapidly. This is sometimes called the carry crash "
    "dynamic and is a well-known feature of the strategy.",
    space_after=8
)

# 2.4
add_heading("2.4  Buy and Hold Benchmark", 2)
add_para(
    "A passive buy-and-hold position in each currency pair serves as a reference benchmark throughout "
    "the analysis. This benchmark is long the foreign currency at all times and reflects the total "
    "return an unhedged foreign currency investor would have realised over the period. It is not "
    "treated as a tradeable strategy but rather as a baseline to contextualise active strategy "
    "performance relative to simply holding the underlying exposure.",
    space_after=8
)

# ══════════════════════════════════════════════════════════════════════════════
# 3. PERFORMANCE TABLE
# ══════════════════════════════════════════════════════════════════════════════
add_heading("3. Performance Results", 1)

add_para(
    "The table below summarises all four strategies across the three analysed currency pairs. "
    "Sharpe ratios are computed using a time-varying risk-free rate sourced from FRED (daily "
    "USD fed funds rate divided by 252). Maximum drawdown is expressed as the largest peak-to-trough "
    "decline in the cumulative equity curve. Win rate measures the proportion of active trading days "
    "with a positive return, excluding flat periods. Profit factor is the ratio of total gross gains "
    "to total gross losses.",
    space_after=10
)

headers = ["Pair", "Strategy", "Sharpe Ratio", "Max Drawdown", "Win Rate", "Profit Factor"]
rows = [
    ["EUR/USD", "MA Crossover",       "-0.044", "-14.1%", "48.1%", "1.059"],
    ["EUR/USD", "RSI Mean Reversion", "-0.900", " -5.4%", "53.6%", "1.138"],
    ["EUR/USD", "Carry Trade",        "-0.510", "-21.7%", "51.4%", "0.977"],
    ["EUR/USD", "Buy and Hold",       "-0.239", "-22.2%", "48.7%", "1.023"],
    ["USD/JPY", "MA Crossover",       "-0.117", "-12.1%", "51.3%", "1.034"],
    ["USD/JPY", "RSI Mean Reversion", "-0.650", "-12.5%", "49.7%", "1.089"],
    ["USD/JPY", "Carry Trade",        "-0.733", "-26.4%", "45.0%", "0.918"],
    ["USD/JPY", "Buy and Hold",       "+0.377", "-14.8%", "54.2%", "1.126"],
    ["GBP/USD", "MA Crossover",       "+0.137", "-12.6%", "52.2%", "1.085"],
    ["GBP/USD", "RSI Mean Reversion", "-0.841", " -8.8%", "49.1%", "0.972"],
    ["GBP/USD", "Carry Trade",        "-0.395", "-24.3%", "49.6%", "0.987"],
    ["GBP/USD", "Buy and Hold",       "-0.241", "-24.6%", "50.4%", "1.014"],
]
make_table(headers, rows, col_widths=[2.8, 4.2, 2.5, 2.8, 2.4, 2.8])

add_para("Table 1: Strategy performance summary, January 2020 to April 2026. "
         "Risk-free rate benchmarked to daily USD fed funds rate (FRED: FEDFUNDS).",
         size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=12)

add_para(
    "Among active strategies, the GBP/USD MA crossover (+0.137 Sharpe) and the USD/JPY buy-and-hold "
    "benchmark (+0.377) stand out as the only configurations that produced a positive risk-adjusted "
    "return on their default parameters. The carry trade was the weakest performer in aggregate, "
    "posting the largest drawdowns across all pairs and negative profit factors on two of three pairs, "
    "indicating the strategy lost money in absolute terms after accounting for costs.",
    space_after=8
)

# ══════════════════════════════════════════════════════════════════════════════
# 4. RISK ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
add_heading("4. Risk Analysis", 1)

add_heading("4.1  Interpreting Negative Sharpe Ratios", 2)
add_para(
    "The prevalence of negative Sharpe ratios across most strategy-pair combinations requires careful "
    "interpretation. A negative Sharpe ratio does not automatically mean a strategy lost money. It "
    "means the strategy failed to generate returns above the risk-free rate in proportion to its "
    "realised volatility. With the Federal Reserve raising rates from near zero to 5.33% between "
    "early 2022 and late 2023, the hurdle rate for any short-term active strategy increased dramatically. "
    "Any strategy generating only modest positive returns, or returns with high variance, would appear "
    "penalised on a Sharpe basis regardless of whether it produced nominal profits.",
    space_after=8
)
add_para(
    "For context, the EURUSD MA crossover recorded a profit factor of 1.059, meaning gross gains "
    "exceeded gross losses by nearly 6%. Its negative Sharpe of -0.044 is almost entirely explained "
    "by the elevated risk-free rate benchmark rather than by strategy losses. The RSI strategies "
    "present a more nuanced picture: the EURUSD RSI posted a profit factor of 1.138 (the highest of "
    "any active strategy) yet a deeply negative Sharpe of -0.900. This is a function of low capital "
    "utilisation. RSI-based models spend a large fraction of time flat, resulting in a volatile, "
    "sparse return distribution that the Sharpe denominator penalises heavily.",
    space_after=10
)

add_heading("4.2  Drawdown Profile", 2)
add_para(
    "Maximum drawdown figures reveal an important risk dimension that Sharpe alone does not capture. "
    "Carry trade strategies recorded the deepest drawdowns across all pairs, reaching 26.4% on "
    "USD/JPY and 24.3% on GBP/USD. These are significant capital impairment events for an unleveraged "
    "position and would be substantially more severe for a fund operating with typical FX leverage. "
    "By contrast, the RSI mean reversion strategy on EURUSD recorded a maximum drawdown of only 5.4%, "
    "making it the most capital-protective configuration in the entire analysis, even if its "
    "Sharpe-adjusted performance was weak.",
    space_after=8
)
add_para(
    "The MA crossover strategies sat in the middle ground, with drawdowns ranging from 12.1% on "
    "USD/JPY to 14.1% on EURUSD. These drawdowns are largely attributable to whipsaw losses during "
    "range-bound periods where the moving averages generate false signals. The 2021 to early 2022 "
    "period of relatively compressed FX volatility was particularly challenging for trend-following "
    "models before the strong directional moves of 2022 provided more favourable conditions.",
    space_after=10
)

add_heading("4.3  Win Rate and Profit Factor", 2)
add_para(
    "Win rates across the board cluster narrowly around 49% to 54%, consistent with the known "
    "statistical property that systematic FX strategies do not rely on high win rates. Instead, "
    "profitability depends on the asymmetry between winning and losing trade magnitudes, captured "
    "by the profit factor. Strategies with a profit factor above 1.0 earned more on winning days "
    "than they lost on losing days, even when win rate was below 50%. The USD/JPY buy-and-hold "
    "benchmark illustrates this well: its 54.2% win rate combined with a 1.126 profit factor "
    "produced the strongest Sharpe in the entire table.",
    space_after=8
)

# ══════════════════════════════════════════════════════════════════════════════
# 5. MARKET CONTEXT
# ══════════════════════════════════════════════════════════════════════════════
add_heading("5. Market Context", 1)

add_para(
    "The 2020 to 2026 period was unusually eventful for global macro and FX markets, and understanding "
    "the strategy results in isolation from this context would be misleading.",
    space_after=8
)

add_heading("5.1  COVID-19 and the 2020 Dollar Rally", 2)
add_para(
    "The initial phase of the data window was dominated by the COVID-19 shock of March 2020, which "
    "triggered a sharp global flight-to-quality bid for the US dollar. EUR/USD fell sharply before "
    "recovering on the back of the Federal Reserve's aggressive QE and dollar liquidity swap line "
    "activation. This period was particularly damaging for carry trade strategies, which were long "
    "foreign currencies at precisely the moment the dollar was surging. Buy-and-hold in EUR/USD "
    "experienced its deepest drawdown during this phase, accounting for a significant portion of "
    "the 22.2% peak-to-trough decline over the full period.",
    space_after=8
)

add_heading("5.2  The 2022 Rate Hiking Cycle", 2)
add_para(
    "The most defining macro event for this dataset was the synchronised global central bank tightening "
    "cycle that began in early 2022 in response to post-pandemic inflation. The Federal Reserve raised "
    "rates from 0.25% to 5.33% in under two years, the fastest tightening in four decades. This had "
    "two direct consequences for the strategies. First, the USD rate differential against EUR and JPY "
    "widened dramatically, which should in theory have supported a carry trade long-USD position. "
    "However, carry trade signals based on the configured threshold logic often lagged the inflection "
    "point, entering positions late and suffering from high-volatility reversals around Fed meeting dates. "
    "Second, the sharp trend in EUR/USD falling from around 1.22 to parity in 2022 provided a strong "
    "trending environment that benefited moving average strategies, particularly on USD/JPY which "
    "trended from 115 to over 151.",
    space_after=8
)

add_heading("5.3  USD/JPY as the Outlier", 2)
add_para(
    "The USD/JPY buy-and-hold benchmark was the strongest performer in the entire table, with a "
    "Sharpe of +0.377. This is directly attributable to the Bank of Japan's sustained ultra-loose "
    "monetary policy throughout the entire period. While every other major central bank was tightening, "
    "the BOJ maintained yield curve control and negative interest rates into 2024, maintaining an "
    "exceptional interest rate differential that drove USD/JPY from roughly 103 to a multi-decade "
    "high of 161. This structural macro divergence created a clean, sustained trend that both "
    "buy-and-hold and trend-following strategies could exploit, explaining why USD/JPY MA crossover "
    "shows the greatest improvement under parameter optimisation (Sharpe improving from -0.12 to "
    "+0.63 with a 10-day / 70-day parameter set).",
    space_after=8
)

add_heading("5.4  GBP/USD and Post-Brexit Volatility", 2)
add_para(
    "GBP/USD was subject to idiosyncratic volatility throughout the period, including lingering "
    "post-Brexit trade adjustment flows, the Truss mini-budget crisis in September 2022 that drove "
    "cable to an all-time low of 1.07, and subsequent recovery. This elevated event-driven volatility "
    "partly explains why the default MA crossover parameters happened to be optimal for GBP/USD, "
    "as the 20/50 window set was calibrated enough to capture medium-term trends without being "
    "excessively reactive to sharp intraday moves that quickly reversed.",
    space_after=8
)

# ══════════════════════════════════════════════════════════════════════════════
# 6. LIMITATIONS
# ══════════════════════════════════════════════════════════════════════════════
add_heading("6. Limitations", 1)

add_heading("6.1  Transaction Cost Assumptions", 2)
add_para(
    "The spread parameters used in this backtest are representative of typical retail to semi-institutional "
    "FX spreads: 0.5 pips for EUR/USD, 0.7 pips for USD/JPY, and 0.6 pips for GBP/USD. These figures "
    "are reasonable under normal market conditions but understate actual trading costs in several "
    "important scenarios. During high-volatility events such as data releases, central bank decisions, "
    "or geopolitical shocks, spreads in these pairs routinely widen to 3 to 10 times their normal "
    "levels. A fully realistic backtest would incorporate spread time-series rather than static "
    "assumptions. Additionally, the slippage factor of 40% of spread is a simplification; actual "
    "market impact depends on position size, time of day, and liquidity regime. At institutional "
    "scale, market impact costs would dwarf the spread assumptions used here.",
    space_after=8
)

add_heading("6.2  In-Sample Parameter Optimisation", 2)
add_para(
    "The MA grid search presented in this report was conducted on the full available dataset without "
    "a held-out out-of-sample period. The improvements observed, such as the USD/JPY Sharpe rising "
    "from -0.12 to +0.63 with optimised parameters, should therefore be treated as in-sample fit "
    "rather than genuine predictive edge. The best parameters identified, fast=10 and slow=70 for "
    "USD/JPY, reflect what worked during a period of exceptional yen weakness driven by BOJ policy "
    "divergence. There is no guarantee these parameters will retain their advantage in a different "
    "macro regime, for example if the BOJ continues normalising rates and USD/JPY enters a "
    "range-bound or downtrending phase.",
    space_after=8
)

add_heading("6.3  Universe Limitations", 2)
add_para(
    "The analysis is restricted to three pairs due to the unavailability of reliable interest rate "
    "data for BRL and TRY in the FRED database. USD/BRL and USD/TRY were fetched and included in "
    "the price data but excluded from carry trade and funding cost calculations. These pairs are "
    "particularly interesting from a carry perspective given historically high local rates, but "
    "incorporating them would require alternative rate data sources and more sophisticated modelling "
    "of devaluation risk and currency controls.",
    space_after=8
)

add_heading("6.4  Single-Asset, Unlevered Framework", 2)
add_para(
    "This backtest evaluates each strategy-pair combination independently. A real FX portfolio would "
    "combine signals across multiple pairs and potentially across strategies, allowing for correlation "
    "diversification that can substantially improve portfolio-level Sharpe ratios even when individual "
    "strategies appear weak. The covariance structure between EUR/USD, USD/JPY, and GBP/USD is "
    "significant: EUR/USD and GBP/USD are historically highly correlated, while USD/JPY carries "
    "partial negative correlation during risk-off regimes. A portfolio allocation framework is "
    "outside the scope of this version of the analysis but would be a natural extension.",
    space_after=8
)

add_heading("6.5  No Regime Detection", 2)
add_para(
    "All three strategies operate on fixed signals without any mechanism to detect whether market "
    "conditions are favourable for trend-following, mean reversion, or carry. In practice, the "
    "profitability of each strategy class is strongly regime-dependent: trend strategies perform "
    "well in directional markets, mean reversion in range-bound conditions, and carry when volatility "
    "is suppressed. Incorporating a volatility regime filter or a macro regime indicator could "
    "materially improve results by activating the appropriate strategy at the appropriate time.",
    space_after=8
)

# ══════════════════════════════════════════════════════════════════════════════
# 7. CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
add_heading("7. Conclusion", 1)

add_para(
    "This backtest exercise demonstrates both the promise and the difficulty of systematic FX trading "
    "during one of the most volatile macroeconomic periods in recent memory. The six-year window from "
    "2020 to 2026 encompassed a global pandemic, zero-rate emergency policy, the fastest hiking cycle "
    "in forty years, a historic yen depreciation, and the UK's post-Brexit adjustment. Against this "
    "backdrop, it would have been extraordinary if simple rule-based strategies had uniformly "
    "generated strong risk-adjusted returns.",
    space_after=8
)
add_para(
    "What the analysis does show is that strategy performance is highly pair-specific and "
    "regime-dependent. The USD/JPY pair, driven by a clear and persistent macro divergence theme, "
    "rewarded both passive holding and trend-following. GBP/USD offered a usable, if modest, trend "
    "signal on default parameters. EUR/USD proved the most difficult pair to trade systematically "
    "under all three strategy frameworks, with only the RSI approach showing any sign of alpha "
    "generation through its profit factor, though not on a risk-adjusted basis given the high "
    "rate environment.",
    space_after=8
)
add_para(
    "The carry trade results are perhaps the most instructive finding for practitioners. Despite "
    "the extreme interest rate differentials that prevailed from 2022 onward, a mechanical carry "
    "strategy failed to generate positive Sharpe ratios. This is consistent with academic evidence "
    "that carry returns are not free: they compensate for the risk of sudden, large reversals at "
    "precisely the moments when risk appetite collapses and leverage must be reduced. A viable "
    "carry programme requires dynamic position sizing, stop-loss discipline, and ideally a "
    "volatility-adjusted entry mechanism that goes beyond the threshold signal used here.",
    space_after=8
)
add_para(
    "Looking ahead, the most productive directions for further research would be: a walk-forward "
    "optimisation to validate parameter choices out-of-sample; a multi-strategy, multi-pair "
    "portfolio combining the three approaches with correlation-aware position sizing; and the "
    "incorporation of volatility regime filters to adapt strategy selection dynamically. The "
    "infrastructure built in this framework, including the kit.py library and the notebook "
    "pipeline, provides a solid foundation for those extensions.",
    space_after=8
)
add_para(
    "In summary, no single strategy dominated across all pairs and all regimes. The MA crossover "
    "showed the most consistent potential when appropriately parameterised, while RSI offered "
    "capital preservation characteristics worth combining with higher-return strategies. The carry "
    "trade, in its current form, does not appear viable without significant risk management "
    "overlays. The honest conclusion from this work is that FX alpha is real but fragile, and "
    "that robust systematic trading requires substantially more adaptability than any fixed-rule "
    "strategy can provide on its own.",
    space_after=12
)

# ══════════════════════════════════════════════════════════════════════════════
# REFERENCES
# ══════════════════════════════════════════════════════════════════════════════
add_heading("References", 1)

refs = [
    ("Lustig, H., Roussanov, N., and Verdelhan, A. (2011). ",
     "\"Common Risk Factors in Currency Markets.\" ",
     "Review of Financial Studies, 24(11), 3731-3777. "
     "[Documents the carry trade risk premium and crash risk in FX markets.]"),
    ("Menkhoff, L., Sarno, L., Schmeling, M., and Schrimpf, A. (2012). ",
     "\"Carry Trades and Global Foreign Exchange Volatility.\" ",
     "Journal of Finance, 67(2), 681-718. "
     "[Shows carry strategies are exposed to volatility crashes; foundational for Section 5.]"),
    ("Neely, C., Weller, P., and Ulrich, J. (2009). ",
     "\"The Adaptive Markets Hypothesis: Evidence from the Foreign Exchange Market.\" ",
     "Journal of Financial and Quantitative Analysis, 44(2), 467-488. "
     "[Examines the time-varying profitability of technical trading rules in FX.]"),
    ("Burnside, C., Eichenbaum, M., Kleshchelski, I., and Rebelo, S. (2011). ",
     "\"Do Peso Problems Explain the Returns to the Carry Trade?\" ",
     "Review of Financial Studies, 24(3), 853-891. "
     "[Addresses the peso problem in carry trade returns, relevant to Section 6 limitations.]"),
    ("Sharpe, W.F. (1994). ",
     "\"The Sharpe Ratio.\" ",
     "Journal of Portfolio Management, 21(1), 49-58. "
     "[Original formulation of the risk-adjusted performance measure used throughout this report.]"),
    ("Lo, A.W. (2002). ",
     "\"The Statistics of Sharpe Ratios.\" ",
     "Financial Analysts Journal, 58(4), 36-52. "
     "[Discusses statistical limitations of Sharpe estimation relevant to Section 4.]"),
    ("Federal Reserve Bank of St. Louis (2024). ",
     "FRED Economic Data: FEDFUNDS, ECBDFR, IRLTLT01JPM156N. ",
     "Retrieved from https://fred.stlouisfed.org"),
    ("Wilder, J.W. (1978). ",
     "New Concepts in Technical Trading Systems. ",
     "Trend Research. [Original RSI specification referenced in Section 2.2.]"),
]

for authors, title, rest in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent    = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-1.0)
    p.paragraph_format.space_after    = Pt(6)
    r1 = p.add_run(authors)
    style_run(r1, size=10)
    r2 = p.add_run(title)
    style_run(r2, size=10, italic=True)
    r3 = p.add_run(rest)
    style_run(r3, size=10)

# ══════════════════════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════════════════════
out_path = "/Users/phamthanh/Documents/Project/fx_backtester/FX_Strategy_Report.docx"
doc.save(out_path)
print(f"Report saved: {out_path}")
