import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from data_fetcher import load_data, fetch_stock_data, save_data
from indicators import add_all_indicators, get_summary_stats
import os

# Sayfa yapılandırması
st.set_page_config(
    page_title="AAPL Stock Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Styling
st.markdown("""
    <style>
    .metric-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

# Başlık
st.title("📊 Apple (AAPL) Hisse Senedi Dashboard")
st.markdown("---")

# Sidebar - Kontroller
st.sidebar.header("⚙️ Ayarlar")

if st.sidebar.button("🔄 Veriyi Yenile"):
    st.warning("Yeni veriler çekiliyor...")
    new_data = fetch_stock_data(ticker="AAPL", period="1mo", interval="1h")
    if new_data is not None:
        save_data(new_data, "stock_data.csv")
        st.success("✅ Veriler güncellendi!")
        st.rerun()

# Veri yükleme
@st.cache_data
def load_and_process_data():
    data = load_data("stock_data.csv")
    if data is not None:
        data = add_all_indicators(data)
    return data

data = load_and_process_data()

if data is None:
    st.error("❌ Veriler yüklenemedi. Lütfen veri_fetcher.py'yi çalıştırın.")
    st.stop()

# Tarih filtreleme
st.sidebar.subheader("📅 Tarih Aralığı")
data['datetime'] = pd.to_datetime(data['datetime'])
min_date = data['datetime'].min()
max_date = data['datetime'].max()

selected_date_range = st.sidebar.slider(
    "Tarih aralığını seçin:",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date),
    format="YYYY-MM-DD"
)

filtered_data = data[
    (data['datetime'] >= selected_date_range[0]) &
    (data['datetime'] <= selected_date_range[1])
]

# Özet İstatistikler
st.sidebar.subheader("📌 Özet İstatistikler")
stats = get_summary_stats(filtered_data)
for key, value in stats.items():
    st.sidebar.metric(key, value)

# Ana görünüm - Özet kartları
st.subheader("📈 Temel Metrikler")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Güncel Fiyat", f"${filtered_data['close'].iloc[-1]:.2f}")

with col2:
    change = ((filtered_data['close'].iloc[-1] / filtered_data['close'].iloc[0]) - 1) * 100
    st.metric("Değişim (%)", f"{change:.2f}%", delta=f"{change:.2f}")

with col3:
    st.metric("24s Yüksek", f"${filtered_data['high'].iloc[-24:].max():.2f}")

with col4:
    st.metric("24s Düşük", f"${filtered_data['low'].iloc[-24:].min():.2f}")

st.markdown("---")

# Sekmeler
tab1, tab2, tab3, tab4 = st.tabs(["📊 Fiyat", "🔧 Teknik Göstergeler", "📋 Veri Tablosu", "📉 Analiz"])

# TAB 1 - Fiyat Grafiği
with tab1:
    st.subheader("Fiyat Trendi")

    fig = go.Figure()

    # Kapanış fiyatı
    fig.add_trace(go.Scatter(
        x=filtered_data['datetime'],
        y=filtered_data['close'],
        mode='lines',
        name='Kapanış Fiyatı',
        line=dict(color='#1f77b4', width=2),
        hovertemplate='<b>%{x|%Y-%m-%d %H:%M}</b><br>Fiyat: $%{y:.2f}<extra></extra>'
    ))

    # SMA 20
    fig.add_trace(go.Scatter(
        x=filtered_data['datetime'],
        y=filtered_data['sma_20'],
        mode='lines',
        name='SMA 20',
        line=dict(color='orange', dash='dash'),
        opacity=0.7
    ))

    # SMA 50
    fig.add_trace(go.Scatter(
        x=filtered_data['datetime'],
        y=filtered_data['sma_50'],
        mode='lines',
        name='SMA 50',
        line=dict(color='red', dash='dash'),
        opacity=0.7
    ))

    fig.update_layout(
        title="AAPL Kapanış Fiyatı ve Hareketli Ortalamalar",
        xaxis_title="Tarih & Saat",
        yaxis_title="Fiyat ($)",
        hovermode='x unified',
        height=500,
        template='plotly_white'
    )

    st.plotly_chart(fig, use_container_width=True)

    # Hacim Grafiği
    col1, col2 = st.columns(2)

    with col1:
        fig_volume = px.bar(
            filtered_data,
            x='datetime',
            y='volume',
            title='İşlem Hacmi',
            labels={'datetime': 'Tarih', 'volume': 'Hacim'},
            color='volume',
            color_continuous_scale='Viridis'
        )
        fig_volume.update_layout(height=400, template='plotly_white')
        st.plotly_chart(fig_volume, use_container_width=True)

    with col2:
        fig_high_low = go.Figure()
        fig_high_low.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['high'],
            fill=None,
            mode='lines',
            name='Yüksek',
            line_color='green'
        ))
        fig_high_low.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['low'],
            fill='tonexty',
            mode='lines',
            name='Düşük',
            line_color='red'
        ))
        fig_high_low.update_layout(
            title='Günlük Yüksek-Düşük Aralığı',
            xaxis_title='Tarih',
            yaxis_title='Fiyat ($)',
            height=400,
            template='plotly_white'
        )
        st.plotly_chart(fig_high_low, use_container_width=True)

# TAB 2 - Teknik Göstergeler
with tab2:
    st.subheader("Teknik Göstergeler")

    col1, col2 = st.columns(2)

    # RSI
    with col1:
        fig_rsi = go.Figure()
        fig_rsi.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['rsi'],
            mode='lines',
            name='RSI',
            line=dict(color='purple')
        ))
        fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
        fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold")
        fig_rsi.update_layout(
            title='RSI (Relative Strength Index)',
            xaxis_title='Tarih',
            yaxis_title='RSI',
            height=400,
            template='plotly_white'
        )
        st.plotly_chart(fig_rsi, use_container_width=True)

    # MACD
    with col2:
        fig_macd = go.Figure()
        fig_macd.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['macd'],
            mode='lines',
            name='MACD',
            line=dict(color='blue')
        ))
        fig_macd.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['macd_signal'],
            mode='lines',
            name='Signal Line',
            line=dict(color='red')
        ))
        fig_macd.add_trace(go.Bar(
            x=filtered_data['datetime'],
            y=filtered_data['macd_hist'],
            name='Histogram',
            marker=dict(color='gray'),
            opacity=0.3
        ))
        fig_macd.update_layout(
            title='MACD (Moving Average Convergence Divergence)',
            xaxis_title='Tarih',
            yaxis_title='MACD',
            height=400,
            template='plotly_white'
        )
        st.plotly_chart(fig_macd, use_container_width=True)

    # Bollinger Bands
    col1, col2 = st.columns(2)

    with col1:
        fig_bb = go.Figure()
        fig_bb.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['close'],
            mode='lines',
            name='Fiyat',
            line=dict(color='black')
        ))
        fig_bb.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['bb_upper'],
            fill=None,
            mode='lines',
            name='Üst Band',
            line_color='red'
        ))
        fig_bb.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['bb_lower'],
            fill='tonexty',
            mode='lines',
            name='Alt Band',
            line_color='green'
        ))
        fig_bb.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['bb_sma'],
            mode='lines',
            name='SMA 20',
            line_color='blue'
        ))
        fig_bb.update_layout(
            title='Bollinger Bands',
            xaxis_title='Tarih',
            yaxis_title='Fiyat ($)',
            height=400,
            template='plotly_white'
        )
        st.plotly_chart(fig_bb, use_container_width=True)

    with col2:
        fig_std = go.Figure()
        fig_std.add_trace(go.Scatter(
            x=filtered_data['datetime'],
            y=filtered_data['std_dev'],
            mode='lines+markers',
            name='Volatility (Std Dev)',
            line=dict(color='darkblue')
        ))
        fig_std.update_layout(
            title='Oynaklık (Standard Deviation)',
            xaxis_title='Tarih',
            yaxis_title='Std Dev',
            height=400,
            template='plotly_white'
        )
        st.plotly_chart(fig_std, use_container_width=True)

# TAB 3 - Veri Tablosu
with tab3:
    st.subheader("📋 Veri Tablosu")

    # Gösterilecek sütunları seç
    display_columns = st.multiselect(
        "Gösterilecek sütunları seçin:",
        options=filtered_data.columns.tolist(),
        default=['datetime', 'open', 'high', 'low', 'close', 'volume', 'sma_20', 'rsi']
    )

    if display_columns:
        # Tabloyu ters sırayla göster (en yenisi en üstte)
        display_data = filtered_data[display_columns].iloc[::-1]

        # Numeric sütunları biçimlendir
        st.dataframe(display_data, use_container_width=True)

        # CSV İndirme
        csv = display_data.to_csv(index=False)
        st.download_button(
            label="📥 CSV olarak indir",
            data=csv,
            file_name="aapl_stock_data.csv",
            mime="text/csv"
        )

# TAB 4 - Analiz
with tab4:
    st.subheader("📊 Detaylı Analiz")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Günlük Değişim Dağılımı")
        fig_dist = px.histogram(
            filtered_data,
            x='daily_return',
            nbins=50,
            title='Günlük Getiri Dağılımı (%)',
            labels={'daily_return': 'Günlük Getiri (%)'},
            color_discrete_sequence=['#1f77b4']
        )
        fig_dist.update_layout(height=400, template='plotly_white')
        st.plotly_chart(fig_dist, use_container_width=True)

    with col2:
        st.markdown("### Fiyat Dağılımı Box Plot")
        fig_box = px.box(
            filtered_data,
            y='close',
            title='Fiyat Kutusu (Box Plot)',
            labels={'close': 'Kapanış Fiyatı ($)'}
        )
        fig_box.update_layout(height=400, template='plotly_white')
        st.plotly_chart(fig_box, use_container_width=True)

    # Korelasyon tablosu
    st.markdown("### 📈 Korelasyon Analizi")
    corr_columns = ['close', 'volume', 'sma_20', 'rsi', 'daily_return']
    available_corr_cols = [col for col in corr_columns if col in filtered_data.columns]

    if available_corr_cols:
        corr_matrix = filtered_data[available_corr_cols].corr()
        fig_corr = px.imshow(
            corr_matrix,
            text_auto=True,
            color_continuous_scale='RdBu_r',
            title='Korelasyon Matrisi'
        )
        fig_corr.update_layout(height=400)
        st.plotly_chart(fig_corr, use_container_width=True)

st.markdown("---")
st.markdown("""
<div style="text-align: center;">
    <p><small>Son güncelleme: {}</small></p>
    <p><small>Dashboard: Streamlit + Plotly | Veri: yfinance</small></p>
</div>
""".format(filtered_data['datetime'].max().strftime("%Y-%m-%d %H:%M")), unsafe_allow_html=True)
