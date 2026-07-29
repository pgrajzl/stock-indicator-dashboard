"""
plot_dashboard.py
Clean matplotlib-based interactive dashboard: two side-by-side dropdowns
(indicator + time range), plotting price with one selected indicator
at a time. Overlay indicators (SMA, EMA, Bollinger) plot on the same
axis as price; sub-panel indicators (RSI, MACD, Volume, OBV) get their
own panel below price.
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import ipywidgets as widgets
from IPython.display import display

plt.rcParams["font.family"] = "serif"

OVERLAY_INDICATORS = {
    "None": [],
    "SMA 20": ["SMA_20"],
    "SMA 50": ["SMA_50"],
    "EMA 20": ["EMA_20"],
    "Bollinger Bands": ["BB_Upper_20", "BB_Mid_20", "BB_Lower_20"],
}

SUBPANEL_INDICATORS = ["Volume", "OBV", "RSI", "MACD"]

RANGE_OPTIONS = {
    "1M": 21,
    "3M": 63,
    "6M": 126,
    "YTD": "ytd",
    "1Y": 252,
    "All": None,
}


def filter_by_range(df, range_label):
    if range_label == "All" or RANGE_OPTIONS[range_label] is None:
        return df
    if range_label == "YTD":
        start = pd.Timestamp(year=df.index.max().year, month=1, day=1)
        return df[df.index >= start]
    n_days = RANGE_OPTIONS[range_label]
    return df.tail(n_days)


def plot_price_with_indicator(df, indicator, range_label, ticker="Ticker"):
    data = filter_by_range(df, range_label)
    is_subpanel = indicator in SUBPANEL_INDICATORS

    if is_subpanel:
        fig, (ax1, ax2) = plt.subplots(
            2, 1, figsize=(11, 7), sharex=True,
            gridspec_kw={"height_ratios": [3, 1.3]}
        )
    else:
        fig, ax1 = plt.subplots(figsize=(11, 6))
        ax2 = None

    # --- Price panel ---
    ax1.plot(data.index, data["Close"], color="black", linewidth=2.0, label="Close")

    if indicator in OVERLAY_INDICATORS:
        cols = OVERLAY_INDICATORS[indicator]
        colors = ["blue", "grey", "orange"]
        for i, col in enumerate(cols):
            style = "--" if "BB_" in col and "Mid" not in col else "-"
            ax1.plot(data.index, data[col], linewidth=1, linestyle=style,
                      color=colors[i % len(colors)], label=col)
        if indicator == "Bollinger Bands":
            ax1.fill_between(data.index, data["BB_Lower_20"], data["BB_Upper_20"],
                              color="grey", alpha=0.1)

    ax1.set_title(f"{ticker} — Close Price" + (f" with {indicator}" if indicator != "None" else ""))
    ax1.set_ylabel("Price ($)")
    ax1.legend(loc="upper left")
    ax1.grid(alpha=0.3)

    # --- Sub-panel ---
    if indicator == "Volume":
        ax2.bar(data.index, data["Volume"], color="lightblue", width=1.0)
        ax2.set_ylabel("Volume")

    elif indicator == "OBV":
        ax2.plot(data.index, data["OBV"], color="purple", linewidth=1.2)
        ax2.set_ylabel("OBV")

    elif indicator == "RSI":
        ax2.plot(data.index, data["RSI_14"], color="teal", linewidth=1.2)
        ax2.axhline(70, color="red", linestyle="--", linewidth=0.8)
        ax2.axhline(30, color="green", linestyle="--", linewidth=0.8)
        ax2.set_ylabel("RSI")
        ax2.set_ylim(0, 100)

    elif indicator == "MACD":
        ax2.plot(data.index, data["MACD"], color="blue", linewidth=1.1, label="MACD")
        ax2.plot(data.index, data["MACD_Signal"], color="orange", linewidth=1.1, label="Signal")
        ax2.bar(data.index, data["MACD_Hist"], color="grey", alpha=0.5, width=1.0)
        ax2.set_ylabel("MACD")
        ax2.legend(loc="upper left", fontsize=8)

    if ax2 is not None:
        ax2.grid(alpha=0.3)
        ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    fig.autofmt_xdate()
    plt.tight_layout()
    plt.show()


def build_interactive_dashboard(df, ticker="Ticker"):
    """
    Creates two side-by-side dropdowns (indicator, time range) and
    links them to plot_price_with_indicator via ipywidgets.
    """
    indicator_options = list(OVERLAY_INDICATORS.keys()) + SUBPANEL_INDICATORS

    indicator_dropdown = widgets.Dropdown(
        options=indicator_options, value="None", description="Indicator:"
    )
    range_dropdown = widgets.Dropdown(
        options=list(RANGE_OPTIONS.keys()), value="1Y", description="Range:"
    )

    controls = widgets.HBox([indicator_dropdown, range_dropdown])

    out = widgets.interactive_output(
        plot_price_with_indicator,
        {
            "df": widgets.fixed(df),
            "indicator": indicator_dropdown,
            "range_label": range_dropdown,
            "ticker": widgets.fixed(ticker),
        },
    )

    display(controls, out)