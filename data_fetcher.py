import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import os

def fetch_stock_data(ticker="AAPL", period="1mo", interval="1h"):
    """
    Hisse senedi verilerini yfinance'den çeker.

    Args:
        ticker: Hisse sembolü (varsayılan: AAPL)
        period: Veri dönemi (varsayılan: 1 ay)
        interval: Veri aralığı (varsayılan: 1 saat)

    Returns:
        DataFrame: Hisse senedi verileri
    """
    try:
        print(f"{ticker} hisse senedi verileri çekiliyor (Son {period})...")

        # yfinance'den veri çek
        data = yf.download(
            ticker,
            period=period,
            interval=interval,
            progress=False
        )

        # Gerekirse reset index
        if isinstance(data.index, pd.DatetimeIndex):
            data.reset_index(inplace=True)
            data.rename(columns={'Date': 'Datetime'}, inplace=True)

        # Sütun isimlerini küçük harfe çevir
        data.columns = [col.lower() for col in data.columns]

        print(f"✅ {len(data)} veri noktası başarıyla çekildi!")

        return data

    except Exception as e:
        print(f"❌ Veri çekme hatası: {e}")
        return None

def save_data(data, filename="stock_data.csv"):
    """
    Verileri CSV dosyasına kaydeder.
    """
    try:
        data.to_csv(filename, index=False)
        print(f"✅ Veriler {filename} dosyasına kaydedildi!")
        return filename
    except Exception as e:
        print(f"❌ Kayıt hatası: {e}")
        return None

def load_data(filename="stock_data.csv"):
    """
    CSV dosyasından verileri yükler.
    """
    if os.path.exists(filename):
        try:
            data = pd.read_csv(filename)
            data['datetime'] = pd.to_datetime(data['datetime'])
            print(f"✅ {filename} dosyası yüklendi ({len(data)} satır)")
            return data
        except Exception as e:
            print(f"❌ Yükleme hatası: {e}")
            return None
    else:
        print(f"⚠️  {filename} dosyası bulunamadı. Yeni veri çekiliyor...")
        data = fetch_stock_data()
        if data is not None:
            save_data(data, filename)
        return data

if __name__ == "__main__":
    # Veri çek ve kaydet
    data = fetch_stock_data(ticker="AAPL", period="1mo", interval="1h")
    if data is not None:
        save_data(data)
        print(f"\nVeri başlığı:")
        print(data.head())
