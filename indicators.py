import pandas as pd
import numpy as np

def calculate_sma(data, column='close', window=20):
    """
    Simple Moving Average (SMA) hesapla.
    """
    return data[column].rolling(window=window, min_periods=1).mean()

def calculate_ema(data, column='close', window=20):
    """
    Exponential Moving Average (EMA) hesapla.
    """
    return data[column].ewm(span=window, adjust=False).mean()

def calculate_rsi(data, column='close', window=14):
    """
    Relative Strength Index (RSI) hesapla.
    """
    delta = data[column].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window, min_periods=1).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window, min_periods=1).mean()

    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_bollinger_bands(data, column='close', window=20, std_dev=2):
    """
    Bollinger Bands hesapla.
    """
    sma = data[column].rolling(window=window, min_periods=1).mean()
    std = data[column].rolling(window=window, min_periods=1).std()

    upper_band = sma + (std * std_dev)
    lower_band = sma - (std * std_dev)

    return sma, upper_band, lower_band

def calculate_macd(data, column='close', fast=12, slow=26, signal=9):
    """
    MACD (Moving Average Convergence Divergence) hesapla.
    """
    ema_fast = data[column].ewm(span=fast, adjust=False).mean()
    ema_slow = data[column].ewm(span=slow, adjust=False).mean()

    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line

    return macd_line, signal_line, histogram

def add_all_indicators(data):
    """
    Tüm teknik göstergeleri DataFrame'e ekle.
    """
    df = data.copy()

    # SMA
    df['sma_20'] = calculate_sma(df, 'close', 20)
    df['sma_50'] = calculate_sma(df, 'close', 50)

    # EMA
    df['ema_12'] = calculate_ema(df, 'close', 12)

    # RSI
    df['rsi'] = calculate_rsi(df, 'close', 14)

    # Bollinger Bands
    df['bb_sma'], df['bb_upper'], df['bb_lower'] = calculate_bollinger_bands(df, 'close', 20, 2)

    # MACD
    df['macd'], df['macd_signal'], df['macd_hist'] = calculate_macd(df, 'close', 12, 26, 9)

    # Min/Max
    df['daily_max'] = df['high'].rolling(window=24, min_periods=1).max()  # Son 24 saat
    df['daily_min'] = df['low'].rolling(window=24, min_periods=1).min()

    # Standard Deviation
    df['std_dev'] = df['close'].rolling(window=20, min_periods=1).std()

    # Daily Return (%)
    df['daily_return'] = df['close'].pct_change() * 100

    return df

def get_summary_stats(data):
    """
    Veri özeti istatistikleri döndür.
    """
    stats = {
        'Current Price': f"${data['close'].iloc[-1]:.2f}",
        'High (24h)': f"${data['high'].iloc[-24:].max():.2f}",
        'Low (24h)': f"${data['low'].iloc[-24:].min():.2f}",
        'Avg Price': f"${data['close'].mean():.2f}",
        'Volume Avg': f"{data['volume'].mean():,.0f}",
        'Last Price': f"${data['close'].iloc[-1]:.2f}",
        'Change (%)': f"{((data['close'].iloc[-1] / data['close'].iloc[0]) - 1) * 100:.2f}%",
        'Volatility (Std Dev)': f"{data['close'].std():.2f}",
        'Total Records': f"{len(data)} entries"
    }
    return stats

if __name__ == "__main__":
    # Test için örnek
    from data_fetcher import load_data

    data = load_data()
    if data is not None:
        data_with_indicators = add_all_indicators(data)
        print("Teknik göstergeler başarıyla eklendi!")
        print(data_with_indicators[['close', 'sma_20', 'rsi', 'macd']].tail())
