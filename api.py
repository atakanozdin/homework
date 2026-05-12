from flask import Flask, jsonify, send_file, request
from flask_cors import CORS
from data_fetcher import load_data, fetch_stock_data, save_data
from indicators import add_all_indicators, get_summary_stats
import pandas as pd
import json
from datetime import datetime
import io

app = Flask(__name__)
CORS(app)

# Veri yükleme
data = load_data("stock_data.csv")
if data is not None:
    data = add_all_indicators(data)

@app.route('/', methods=['GET'])
def home():
    """API Ana Sayfası - Mevcut endpoints'i listele"""
    return jsonify({
        "message": "Apple (AAPL) Stock API",
        "version": "1.0.0",
        "endpoints": {
            "/api/data": "Tüm veri JSON formatında",
            "/api/latest": "En son 10 veri noktası",
            "/api/summary": "Özet istatistikler",
            "/api/indicators": "Teknik göstergeler",
            "/api/data/csv": "CSV dosyası olarak indir",
            "/api/price/current": "Güncel fiyat",
            "/api/price/range": "Belirtilen tarih aralığı fiyatları",
            "/api/sma": "Simple Moving Average",
            "/api/rsi": "Relative Strength Index",
            "/api/macd": "MACD göstergesi",
            "/api/refresh": "Verileri yenile"
        }
    })

@app.route('/api/data', methods=['GET'])
def get_all_data():
    """Tüm veriyi JSON formatında döndür"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    limit = request.args.get('limit', default=None, type=int)
    df = data if limit is None else data.tail(limit)

    return jsonify({
        "count": len(df),
        "data": df.to_dict(orient='records')
    })

@app.route('/api/latest', methods=['GET'])
def get_latest():
    """En son 10 veri noktası"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    n = request.args.get('n', default=10, type=int)
    latest_data = data.tail(n).to_dict(orient='records')

    return jsonify({
        "count": len(latest_data),
        "data": latest_data
    })

@app.route('/api/summary', methods=['GET'])
def get_summary():
    """Özet istatistikleri döndür"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    stats = get_summary_stats(data)
    return jsonify({
        "summary": stats,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/indicators', methods=['GET'])
def get_indicators():
    """Tüm teknik göstergeler"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    latest = data.iloc[-1]

    indicators = {
        "price": {
            "current": f"${latest['close']:.2f}",
            "open": f"${latest['open']:.2f}",
            "high": f"${latest['high']:.2f}",
            "low": f"${latest['low']:.2f}"
        },
        "moving_averages": {
            "sma_20": f"${latest['sma_20']:.2f}",
            "sma_50": f"${latest['sma_50']:.2f}",
            "ema_12": f"${latest['ema_12']:.2f}"
        },
        "momentum": {
            "rsi": f"{latest['rsi']:.2f}",
            "macd": f"{latest['macd']:.4f}",
            "macd_signal": f"{latest['macd_signal']:.4f}",
            "macd_histogram": f"{latest['macd_hist']:.4f}"
        },
        "volatility": {
            "std_dev": f"{latest['std_dev']:.2f}",
            "daily_return": f"{latest['daily_return']:.2f}%"
        },
        "bands": {
            "upper_band": f"${latest['bb_upper']:.2f}",
            "middle_band": f"${latest['bb_sma']:.2f}",
            "lower_band": f"${latest['bb_lower']:.2f}"
        }
    }

    return jsonify(indicators)

@app.route('/api/price/current', methods=['GET'])
def get_current_price():
    """Güncel fiyat"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    latest = data.iloc[-1]
    return jsonify({
        "symbol": "AAPL",
        "price": latest['close'],
        "currency": "USD",
        "timestamp": latest['datetime'].isoformat()
    })

@app.route('/api/price/range', methods=['GET'])
def get_price_range():
    """Belirtilen tarih aralığı fiyatları"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    start_date = request.args.get('start')
    end_date = request.args.get('end')

    if not start_date or not end_date:
        return jsonify({"error": "start ve end parametreleri gerekli"}), 400

    df = data[
        (data['datetime'] >= start_date) &
        (data['datetime'] <= end_date)
    ]

    return jsonify({
        "count": len(df),
        "start_date": start_date,
        "end_date": end_date,
        "data": df[['datetime', 'open', 'high', 'low', 'close', 'volume']].to_dict(orient='records')
    })

@app.route('/api/sma', methods=['GET'])
def get_sma():
    """Simple Moving Average"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    window = request.args.get('window', default=20, type=int)
    latest = data.tail(window)

    return jsonify({
        "indicator": "Simple Moving Average",
        "window": window,
        "current_sma": f"${latest['sma_20'].iloc[-1]:.2f}",
        "data": latest[['datetime', 'close', 'sma_20']].to_dict(orient='records')
    })

@app.route('/api/rsi', methods=['GET'])
def get_rsi():
    """Relative Strength Index"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    latest = data.tail(14)
    current_rsi = latest['rsi'].iloc[-1]

    signal = "Overbought" if current_rsi > 70 else "Oversold" if current_rsi < 30 else "Neutral"

    return jsonify({
        "indicator": "RSI",
        "current_rsi": f"{current_rsi:.2f}",
        "signal": signal,
        "thresholds": {"overbought": 70, "oversold": 30},
        "data": latest[['datetime', 'rsi']].to_dict(orient='records')
    })

@app.route('/api/macd', methods=['GET'])
def get_macd():
    """MACD Indicator"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    latest = data.tail(26)
    current = latest.iloc[-1]

    signal = "Bullish" if current['macd'] > current['macd_signal'] else "Bearish"

    return jsonify({
        "indicator": "MACD",
        "macd": f"{current['macd']:.4f}",
        "signal_line": f"{current['macd_signal']:.4f}",
        "histogram": f"{current['macd_hist']:.4f}",
        "signal": signal,
        "data": latest[['datetime', 'macd', 'macd_signal', 'macd_hist']].to_dict(orient='records')
    })

@app.route('/api/data/csv', methods=['GET'])
def download_csv():
    """CSV dosyası olarak veriyi indir"""
    if data is None:
        return jsonify({"error": "Veri yüklenemedi"}), 400

    # CSV oluştur
    csv_buffer = io.StringIO()
    data.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)

    # BytesIO'ya dönüştür
    csv_bytes = io.BytesIO(csv_buffer.getvalue().encode('utf-8'))

    return send_file(
        csv_bytes,
        mimetype='text/csv',
        as_attachment=True,
        download_name='aapl_stock_data.csv'
    )

@app.route('/api/refresh', methods=['POST'])
def refresh_data():
    """Veriyi yenile"""
    global data

    try:
        new_data = fetch_stock_data(ticker="AAPL", period="1mo", interval="1h")
        if new_data is not None:
            save_data(new_data, "stock_data.csv")
            data = add_all_indicators(new_data)
            return jsonify({
                "message": "Veriler başarıyla güncellendi",
                "records": len(data),
                "timestamp": datetime.now().isoformat()
            }), 200
        else:
            return jsonify({"error": "Veriler çekilenemedi"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """API sağlık kontrolü"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "data_records": len(data) if data is not None else 0
    })

# Hata işleme
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint bulunamadı"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Sunucu hatası"}), 500

if __name__ == '__main__':
    print("🚀 Flask API başlatılıyor...")
    print("📍 http://localhost:5000")
    print("📚 Belgeler: http://localhost:5000")
    app.run(debug=True, port=5000)
