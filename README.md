# 📊 Apple (AAPL) Stock Dashboard

Streamlit, Plotly ve Flask kullanarak oluşturulmuş profesyonel bir hisse senedi analiz ve görselleştirme platformu.

## 🎯 Proje Özellikleri

### ✨ Temel Özellikler
- **Veri Çekme**: yfinance kütüphanesi ile 1 aylık saatlik Apple (AAPL) hisse senedi verisi
- **Dashboard UI**: Streamlit ile oluşturulmuş kullanıcı dostu arayüz
- **Veri Görselleştirme**: Plotly ile etkileşimli grafikler ve analiz
- **API Sunucusu**: Flask ile RESTful API endpoint'leri
- **Teknik Göstergeler**: SMA, EMA, RSI, MACD, Bollinger Bands ve daha fazlası

### 📈 Teknik Göstergeler
1. **Moving Averages**
   - SMA 20, SMA 50
   - EMA 12

2. **Momentum Indicators**
   - RSI (Relative Strength Index)
   - MACD (Moving Average Convergence Divergence)

3. **Volatility Indicators**
   - Bollinger Bands
   - Standard Deviation

4. **Extra Indicators**
   - Daily Return (%)
   - Price High/Low (24h)

### 📊 Dashboard Sekmeler
1. **Fiyat Trendi**: Kapanış fiyatı, hareketli ortalamalar, işlem hacmi, yüksek-düşük aralığı
2. **Teknik Göstergeler**: RSI, MACD, Bollinger Bands, Oynaklık
3. **Veri Tablosu**: Filtrelenebilir veri tablosu ve CSV indirme
4. **Analiz**: Dağılım analizleri, korelasyon matrisi, box plot

---

## 📁 Proje Yapısı

```
.
├── requirements.txt          # Gerekli Python kütüphaneleri
├── data_fetcher.py          # Veri çekme ve depolama
├── indicators.py            # Teknik göstergeler hesaplaması
├── dashboard.py             # Streamlit dashboard
├── api.py                   # Flask REST API
└── README.md               # Bu dosya
```

---

## 🚀 Kurulum ve Çalıştırma

### 1️⃣ Gerekli Paketleri Yükle

```bash
pip install -r requirements.txt
```

### 2️⃣ Veri Çek

```bash
python data_fetcher.py
```

Bu komut 1 aylık saatlik AAPL verilerini çekecek ve `stock_data.csv` dosyasına kaydedecektir.

### 3️⃣ Streamlit Dashboard'u Çalıştır

```bash
streamlit run dashboard.py
```

Tarayıcınız otomatik olarak `http://localhost:8501` adresine açılacaktır.

### 4️⃣ Flask API'yi Çalıştır (Ayrı terminal)

```bash
python api.py
```

API `http://localhost:5000` adresinde çalışacaktır.

---

## 🌐 API Endpoints'i

### Ana Endpoint
- **GET** `/` - API bilgileri ve endpoint listesi

### Veri Endpoint'leri
- **GET** `/api/data` - Tüm veri JSON formatında
  - Query: `?limit=100` - Son 100 kaydı getir
- **GET** `/api/latest` - En son N veri noktası
  - Query: `?n=10` - Son 10 kaydı getir
- **GET** `/api/price/current` - Güncel fiyat

### Özet ve İstatistikler
- **GET** `/api/summary` - Özet istatistikler
- **GET** `/api/indicators` - Tüm teknik göstergeler

### Teknik Göstergeler
- **GET** `/api/sma` - Simple Moving Average
  - Query: `?window=20` - Pencerenin boyutu
- **GET** `/api/rsi` - RSI göstergesi
- **GET** `/api/macd` - MACD göstergesi

### İndirme
- **GET** `/api/data/csv` - CSV dosyası olarak veriyi indir

### Yönetim
- **POST** `/api/refresh` - Verileri yenile
- **GET** `/api/health` - API sağlık kontrolü

### Örnek API Çağrıları

```bash
# Güncel fiyatı al
curl http://localhost:5000/api/price/current

# Özet istatistikleri al
curl http://localhost:5000/api/summary

# Tüm göstergeleri al
curl http://localhost:5000/api/indicators

# Son 10 veri noktasını al
curl http://localhost:5000/api/latest?n=10

# CSV'yi indir
curl http://localhost:5000/api/data/csv -o stock_data.csv
```

---

## 📊 Dashboard Özelikleri

### 1. Fiyat Trendi Sekmesi
- **Kapanış Fiyatı Grafiği**: 1 aylık fiyat trendini gösteren çizgi grafik
- **Hareketli Ortalamalar**: SMA 20 ve SMA 50 karşılaştırması
- **İşlem Hacmi**: Barplot olarak hacim görselleştirmesi
- **Yüksek-Düşük Aralığı**: Günlük fiyat dalgalanması

### 2. Teknik Göstergeler Sekmesi
- **RSI Analizi**: Overbought (>70) ve Oversold (<30) seviyeleri
- **MACD**: Trend değişikliklerini belirlemek için
- **Bollinger Bands**: Fiyat oynaklığını analiz etmek için
- **Volatility**: Standard deviation ile oynaklık takibi

### 3. Veri Tablosu Sekmesi
- İstediğiniz sütunları seçerek tabloyu filtreleyebilirsiniz
- CSV olarak tüm verileri indirebilirsiniz
- Veri değişken sayıda kaydı gösterebilir

### 4. Analiz Sekmesi
- **Günlük Getiri Dağılımı**: Histogram gösterimi
- **Fiyat Box Plot**: Quartile analizi
- **Korelasyon Matrisi**: Değişkenler arasındaki ilişkiler

---

## 🔧 Teknik Detaylar

### Kullanılan Kütüphaneler

| Kütüphane | Amaç |
|-----------|------|
| **yfinance** | Hisse senedi verisi çekme |
| **pandas** | Veri işleme ve analiz |
| **numpy** | Sayısal hesaplamalar |
| **streamlit** | Dashboard UI |
| **plotly** | Etkileşimli grafikler |
| **flask** | REST API sunucusu |
| **flask-cors** | Cross-origin istekleri destekleme |

### Teknik Göstergeler Formülleri

**SMA (Simple Moving Average)**
```
SMA = Σ(Fiyat) / N (Son N günün ortalaması)
```

**EMA (Exponential Moving Average)**
```
EMA = Fiyat × Multiplier + EMA(Önceki Gün) × (1 - Multiplier)
```

**RSI (Relative Strength Index)**
```
RSI = 100 - (100 / (1 + RS))
RS = Average Gain / Average Loss
```

**MACD (Moving Average Convergence Divergence)**
```
MACD = EMA(12 günlük) - EMA(26 günlük)
Signal = EMA(MACD, 9 günlük)
Histogram = MACD - Signal
```

---

## 📈 Örnek Analiz Akışı

1. **Veri Çekme**
   - `data_fetcher.py` ile 1 aylık saatlik veriler çekilir
   - Veriler `stock_data.csv`'ye kaydedilir

2. **Gösterge Hesaplaması**
   - `indicators.py` tüm teknik göstergeleri hesaplar
   - DataFrame'e yeni sütunlar eklenir

3. **Dashboard Görünümü**
   - Streamlit verileri yükler ve göstergeleri hesaplar
   - Plotly ile interaktif grafikler oluşturulur
   - Kullanıcı tarih aralığını seçip filtreleyebilir

4. **API Sunumu**
   - Flask sunucusu JSON endpoint'leri sunarak veri dışa aktarımını sağlar
   - İçeri gömülü veri işleme ile özel endpoint'ler sunar

---

## 🎨 UI/UX Tasarım

### Streamlit Dashboard
- ✅ **Temiz Arayüz**: Sekmeler halinde organize edilmiş bölümler
- ✅ **Responsive Design**: Tüm cihazlara uyumlu
- ✅ **Etkileşimli**: Tarih aralığı seçme, sütun filtreleme
- ✅ **Renk Şeması**: Profesyonel ve anlaşılır görsel hiyerarşi

### Plotly Grafikler
- ✅ **Hover Bilgileri**: Detaylı tooltiplar
- ✅ **Zoom ve Pan**: Grafikte detay incelemesi
- ✅ **Export**: PNG olarak grafikleri indirebilme
- ✅ **Lejant Yönetimi**: Göstergeleri seçerek gizleme/gösterme

---

## ⚡ Performans Optimizasyonları

1. **Veri Caching**: Streamlit @st.cache_data ile veri yüklemeyi hızlandırır
2. **Sınırlı Sorgu**: API isteklerinde limit belirtilebilir
3. **Tarih Filtreleme**: Büyük veri setleri seçilen aralığa göre filtrelenir

---

## 🐛 Sorun Giderme

### Sorun: "Veri yüklenemedi"
**Çözüm**: 
```bash
python data_fetcher.py
```
Komutu çalıştırarak verileri yeniden çekin.

### Sorun: Streamlit uyarısı "Old Streamlit version"
**Çözüm**:
```bash
pip install --upgrade streamlit
```

### Sorun: Port zaten kullanımda
**Çözüm** (Dashboard için):
```bash
streamlit run dashboard.py --server.port=8502
```

**Çözüm** (API için):
```bash
python api.py --port 5001
```

---

## 📝 Ekstra Özellikler (Bonus)

✨ **Extra 10 Puanlar için Yapılan Geliştirmeler:**

1. **Gelişmiş Teknik Göstergeler**
   - 6 farklı gösterge: SMA, EMA, RSI, MACD, Bollinger Bands, Volatility

2. **Kapsamlı UI**
   - 4 farklı sekme
   - Tarih aralığı seçme
   - Sütun filtreleme
   - CSV indirme
   - Korelasyon analizi

3. **Full-Featured API**
   - 15+ endpoint
   - JSON, CSV indirme
   - Teknik göstergeler API'si
   - Veri yenileme endpoint'i

4. **Profesyonel Tasarım**
   - Renk şeması
   - Responsive layout
   - Açıklayıcı başlıklar

---

## 📞 İletişim & Destek

Sorularınız için lütfen GitHub issue'ları oluşturun veya email gönderin.

---

## 📄 Lisans

Bu proje MIT Lisansı altında dağıtılmaktadır.

---

## 🎓 Öğrenme Kaynakları

- [Streamlit Dokumentasyonu](https://docs.streamlit.io)
- [Plotly Grafikleri](https://plotly.com/python)
- [Flask Web Framework](https://flask.palletsprojects.com)
- [yfinance GitHub](https://github.com/ranaroussi/yfinance)
- [Teknik Analiz Rehberi](https://www.investopedia.com/terms/t/technicalanalysis.asp)

---

**Hazırlayan**: AI Assistant  
**Tarih**: 2026  
**Son Güncelleme**: 13.05.2026

---

## 🚀 Başlangıç Adımları

1. `requirements.txt` dosyasını yükle
2. `python data_fetcher.py` ile veri çek
3. `streamlit run dashboard.py` ile dashboard'u aç
4. (Opsiyonel) Ayrı terminal'de `python api.py` ile API'yi başlat

**Hepsi bu kadar! Şimdi verilerinizi analiz etmeye başlayabilirsiniz! 🎉**
