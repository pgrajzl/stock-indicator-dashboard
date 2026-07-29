"""
indicators.py
Computes technical indicators on OHLCV data: SMA, EMA, Bollinger Bands,
RSI, MACD, and OBV. Each function takes a DataFrame with at least a
'Close' column (and 'Volume' for OBV) and returns the input DataFrame
with new indicator columns appended.
"""

import pandas as pd
import numpy as np


def add_sma(df, window=20, col="Close"):
    df[f"SMA_{window}"] = df[col].rolling(window=window).mean()
    return df


def add_ema(df, window=20, col="Close"):
    df[f"EMA_{window}"] = df[col].ewm(span=window, adjust=False).mean()
    return df


def add_bollinger_bands(df, window=20, num_std=2, col="Close"):
    sma = df[col].rolling(window=window).mean()
    std = df[col].rolling(window=window).std()
    df[f"BB_Mid_{window}"] = sma
    df[f"BB_Upper_{window}"] = sma + num_std * std
    df[f"BB_Lower_{window}"] = sma - num_std * std
    return df


def add_rsi(df, window=14, col="Close"):
    delta = df[col].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=window).mean()
    avg_loss = loss.rolling(window=window).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    df[f"RSI_{window}"] = rsi
    return df


def add_macd(df, fast=12, slow=26, signal=9, col="Close"):
    ema_fast = df[col].ewm(span=fast, adjust=False).mean()
    ema_slow = df[col].ewm(span=slow, adjust=False).mean()

    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line

    df["MACD"] = macd_line
    df["MACD_Signal"] = signal_line
    df["MACD_Hist"] = histogram
    return df


def add_obv(df, close_col="Close", volume_col="Volume"):
    direction = np.sign(df[close_col].diff()).fillna(0)
    df["OBV"] = (direction * df[volume_col]).cumsum()
    return df


def compute_all_indicators(df):
    """Convenience function to compute the full default indicator set."""
    df = add_sma(df, window=20)
    df = add_sma(df, window=50)
    df = add_ema(df, window=20)
    df = add_bollinger_bands(df, window=20, num_std=2)
    df = add_rsi(df, window=14)
    df = add_macd(df)
    df = add_obv(df)
    return df