import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from scipy.signal import argrelextrema
import warnings
warnings.filterwarnings('ignore')

# إعدادات الصفحة
st.set_page_config(
    page_title="كاشف موجات وولف - السوق السعودي",
    page_icon="🐺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS للتنسيق
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeeba;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
    .info-box {
        background-color: #cce5ff;
        border: 1px solid #b8daff;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1E88E5;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# قائمة الأسهم السعودية الرئيسية
SAUDI_STOCKS = {
    "2222.SR": "أرامكو السعودية",
    "1180.SR": "الأهلي السعودي",
    "1010.SR": "الرياض",
    "1150.SR": "مجموعة سامبا",
    "2010.SR": "سابك",
    "1020.SR": "بنك الجزيرة",
    "1030.SR": "الاستثمار",
    "1050.SR": "بنك البلاد",
    "1060.SR": "الأول",
    "1080.SR": "العربي الوطني",
    "1120.SR": "الراجحي",
    "1140.SR": "البنك السعودي الفرنسي",
    "1182.SR": "أملاك",
    "1183.SR": "سهل",
    "1211.SR": "معادن",
    "1212.SR": "أسترا الصناعية",
    "2001.SR": "كيمانول",
    "2002.SR": "بترو رابغ",
    "2020.SR": "سبكيم العالمية",
    "2030.SR": "المصافي",
    "2040.SR": "الخزف",
    "2050.SR": "صافولا",
    "2060.SR": "التصنيع",
    "2070.SR": "الغاز",
    "2080.SR": "غذاء",
    "2090.SR": "جرير",
    "2100.SR": "وفرة",
    "2110.SR": "فيبكو",
    "2120.SR": "ساتورب",
    "2130.SR": "صدق",
    "2140.SR": "أيان",
    "2150.SR": "زجاج",
    "2160.SR": "أمانة",
    "2170.SR": "الاتصالات",
    "2180.SR": "فلبي",
    "2190.SR": "سيسكو",
    "2200.SR": "أنابيب",
    "2210.SR": "نماء",
    "2220.SR": "معدنية",
    "2230.SR": "الكيميائية",
    "2240.SR": "الزامل",
    "2250.SR": "المجموعة السعودية",
    "2270.SR": "سدافكو",
    "2280.SR": "المراعي",
    "2290.SR": "ينساب",
    "2300.SR": "صناعة الورق",
    "2310.SR": "سبكيم",
    "2320.SR": "البابطين",
    "2330.SR": "المتقدمة",
    "2340.SR": "العبداللطيف",
    "2350.SR": "كيان",
    "2360.SR": "الفخارية",
    "2370.SR": "مسك",
    "2380.SR": "بترورابغ",
    "4001.SR": "أسمنت الرياض",
    "4002.SR": "أسمنت الجنوبية",
    "4003.SR": "أسمنت المدينة",
    "4004.SR": "أسمنت الشمالية",
    "4005.SR": "أسمنت أم القرى",
    "4006.SR": "أسمنت نجران",
    "4007.SR": "أسمنت الشرقية",
    "4008.SR": "أسمنت القصيم",
    "4009.SR": "أسمنت العربية",
    "4010.SR": "أسمنت ينبع",
    "4011.SR": "أسمنت حائل",
    "4012.SR": "أسمنت الجوف",
    "4013.SR": "أسمنت تبوك",
    "7010.SR": "الاتصالات",
    "7020.SR": "موبايلي",
    "7030.SR": "زين",
    "7040.SR": "اتحاد اتصالات",
    "4030.SR": "البحري",
    "4031.SR": "الخدمات الأرضية",
    "4040.SR": "سابتكو",
    "4050.SR": "ساسكو",
    "4110.SR": "مبرد",
    "4260.SR": "بدجت",
    "4261.SR": "ذيب",
    "4262.SR": "لومي",
    "4263.SR": "سرك",
    "6001.SR": "حلواني",
    "6002.SR": "هرفي",
    "6004.SR": "الأسماك",
    "6010.SR": "نادك",
    "6012.SR": "ريدان",
    "6013.SR": "التنمية الغذائية",
    "6014.SR": "الآبار",
    "6015.SR": "الثروة الغذائية",
    "6020.SR": "جاكو",
    "6040.SR": "تبوك الزراعية",
    "6050.SR": "حائل الزراعية",
    "6060.SR": "الشرقية الزراعية",
    "6070.SR": "الجوف الزراعية",
    "6090.SR": "جازادكو",
    "8010.SR": "التعاونية",
    "8012.SR": "جزيرة تكافل",
    "8020.SR": "ملاذ",
    "8030.SR": "ميدغلف",
    "8040.SR": "أليانز",
    "8050.SR": "سلامة",
    "8060.SR": "ولاء",
    "8070.SR": "الدرع العربي",
    "8100.SR": "سايكو",
    "8120.SR": "إتحاد الخليج",
    "8150.SR": "أسيج",
    "8160.SR": "التأمين العربية",
    "8170.SR": "الاتحاد التجاري",
    "8180.SR": "الصقر",
    "8190.SR": "المتحدة",
    "8200.SR": "الإعادة",
    "8210.SR": "بوبا",
    "8230.SR": "تكافل الراجحي",
    "8240.SR": "أمانة",
    "8250.SR": "جي آي جي",
    "8260.SR": "الخليجية",
    "8270.SR": "بروج",
    "8280.SR": "العالمية",
    "8300.SR": "الوطنية",
    "8310.SR": "أمانة",
    "8311.SR": "عناية",
}


class WolfeWaveDetector:
    """كاشف موجات وولف"""
    
    def __init__(self, data, tolerance=0.02):
        self.data = data
        self.tolerance = tolerance
        self.waves = []
    
    def find_pivots(self, order=5):
        """إيجاد نقاط الارتكاز (القمم والقيعان)"""
        highs = self.data['High'].values
        lows = self.data['Low'].values
        
        # إيجاد القمم
        peak_indices = argrelextrema(highs, np.greater, order=order)[0]
        # إيجاد القيعان
        trough_indices = argrelextrema(lows, np.less, order=order)[0]
        
        peaks = [(i, highs[i], 'peak') for i in peak_indices]
        troughs = [(i, lows[i], 'trough') for i in trough_indices]
        
        # دمج وترتيب حسب الموقع
        pivots = sorted(peaks + troughs, key=lambda x: x[0])
        
        return pivots
    
    def validate_wolfe_wave_bullish(self, p1, p2, p3, p4, p5):
        """التحقق من صحة موجة وولف الصاعدة"""
        try:
            # النقطة 1: قاع
            # النقطة 2: قمة
            # النقطة 3: قاع أعلى من 1
            # النقطة 4: قمة بين 1 و 2
            # النقطة 5: قاع على خط 1-3 الممتد
            
            idx1, val1 = p1
            idx2, val2 = p2
            idx3, val3 = p3
            idx4, val4 = p4
            idx5, val5 = p5
            
            # التحقق من الترتيب الزمني
            if not (idx1 < idx2 < idx3 < idx4 < idx5):
                return False
            
            # التحقق من نمط الموجة
            # النقطة 2 يجب أن تكون قمة (أعلى من 1 و 3)
            if not (val2 > val1 and val2 > val3):
                return False
            
            # النقطة 4 يجب أن تكون قمة أقل من 2
            if not (val4 < val2 and val4 > val3):
                return False
            
            # حساب خط 1-3
            slope_13 = (val3 - val1) / (idx3 - idx1)
            expected_val5 = val1 + slope_13 * (idx5 - idx1)
            
            # التحقق من أن النقطة 5 قريبة من خط 1-3
            tolerance_range = abs(val3 - val1) * self.tolerance * 3
            if not (expected_val5 - tolerance_range <= val5 <= expected_val5 + tolerance_range):
                return False
            
            # حساب خط 2-4 للهدف
            slope_24 = (val4 - val2) / (idx4 - idx2)
            
            # حساب نقطة الهدف (تقاطع خط 1-3 مع خط 2-4 الممتد)
            # أو الهدف البسيط
            target_idx = idx5 + (idx5 - idx1)
            target_price = val2 + slope_24 * (target_idx - idx2)
            
            return True, {
                'type': 'bullish',
                'points': {
                    1: (idx1, val1),
                    2: (idx2, val2),
                    3: (idx3, val3),
                    4: (idx4, val4),
                    5: (idx5, val5)
                },
                'target_idx': target_idx,
                'target_price': target_price,
                'slope_13': slope_13,
                'slope_24': slope_24
            }
            
        except Exception as e:
            return False
    
    def find_wolfe_waves(self, wave_type='bullish'):
        """البحث عن موجات وولف"""
        pivots = self.find_pivots(order=3)
        waves_found = []
        
        if len(pivots) < 5:
            return waves_found
        
        # البحث عن التوليفات الممكنة
        for i in range(len(pivots) - 4):
            for j in range(i + 1, len(pivots) - 3):
                for k in range(j + 1, len(pivots) - 2):
                    for l in range(k + 1, len(pivots) - 1):
                        for m in range(l + 1, len(pivots)):
                            p1 = (pivots[i][0], pivots[i][1])
                            p2 = (pivots[j][0], pivots[j][1])
                            p3 = (pivots[k][0], pivots[k][1])
                            p4 = (pivots[l][0], pivots[l][1])
                            p5 = (pivots[m][0], pivots[m][1])
                            
                            if wave_type == 'bullish':
                                result = self.validate_wolfe_wave_bullish(p1, p2, p3, p4, p5)
                                if result and result != False:
                                    waves_found.append(result[1])
        
        # تصفية والحصول على أفضل موجة
        if waves_found:
            # اختيار الموجة الأحدث
            waves_found = sorted(waves_found, key=lambda x: x['points'][5][0], reverse=True)
        
        return waves_found[:3]  # إرجاع أفضل 3 موجات


def get_stock_data(symbol, period='1y', interval='1d'):
    """جلب بيانات السهم"""
    try:
        stock = yf.Ticker(symbol)
        data = stock.history(period=period, interval=interval)
        if data.empty:
            return None
        return data
    except Exception as e:
        st.error(f"خطأ في جلب البيانات: {e}")
        return None


def plot_wolfe_wave(data, wave_info, symbol_name):
    """رسم موجة وولف مع خط الهدف"""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                       vertical_spacing=0.05,
                       row_heights=[0.7, 0.3])
    
    # رسم الشموع اليابانية
    fig.add_trace(
        go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name='السعر',
            increasing_line_color='#26A69A',
            decreasing_line_color='#EF5350'
        ),
        row=1, col=1
    )
    
    if wave_info:
        points = wave_info['points']
        dates = data.index
        
        # رسم نقاط الموجة
        for point_num, (idx, val) in points.items():
            if idx < len(dates):
                fig.add_trace(
                    go.Scatter(
                        x=[dates[idx]],
                        y=[val],
                        mode='markers+text',
                        marker=dict(size=15, color='yellow', symbol='circle'),
                        text=[f'P{point_num}'],
                        textposition='top center',
                        textfont=dict(size=12, color='white'),
                        name=f'نقطة {point_num}',
                        showlegend=False
                    ),
                    row=1, col=1
                )
        
        # رسم خط 1-3 (خط الدعم)
        idx1, val1 = points[1]
        idx3, val3 = points[3]
        idx5, val5 = points[5]
        
        if idx1 < len(dates) and idx5 < len(dates):
            # تمديد خط 1-3 للأمام
            slope_13 = wave_info['slope_13']
            extend_periods = min(30, len(dates) - idx5)
            end_idx = min(idx5 + extend_periods, len(dates) - 1)
            end_val = val1 + slope_13 * (end_idx - idx1)
            
            fig.add_trace(
                go.Scatter(
                    x=[dates[idx1], dates[idx3], dates[end_idx]],
                    y=[val1, val3, end_val],
                    mode='lines',
                    line=dict(color='#00BCD4', width=2, dash='solid'),
                    name='خط 1-3 (الدعم)',
                ),
                row=1, col=1
            )
        
        # رسم خط 2-4
        idx2, val2 = points[2]
        idx4, val4 = points[4]
        
        if idx2 < len(dates) and idx4 < len(dates):
            slope_24 = wave_info['slope_24']
            extend_periods = min(50, len(dates) - idx4)
            end_idx_24 = min(idx4 + extend_periods, len(dates) - 1)
            end_val_24 = val2 + slope_24 * (end_idx_24 - idx2)
            
            fig.add_trace(
                go.Scatter(
                    x=[dates[idx2], dates[idx4], dates[end_idx_24]],
                    y=[val2, val4, end_val_24],
                    mode='lines',
                    line=dict(color='#FF9800', width=2, dash='dash'),
                    name='خط 2-4',
                ),
                row=1, col=1
            )
        
        # رسم خطوط الموجة
        wave_x = [dates[points[i][0]] for i in range(1, 6) if points[i][0] < len(dates)]
        wave_y = [points[i][1] for i in range(1, 6) if points[i][0] < len(dates)]
        
        fig.add_trace(
            go.Scatter(
                x=wave_x,
                y=wave_y,
                mode='lines',
                line=dict(color='#E91E63', width=2),
                name='موجة وولف',
            ),
            row=1, col=1
        )
        
        # رسم خط الهدف
        target_price = wave_info['target_price']
        if idx5 < len(dates):
            # خط أفقي للهدف
            fig.add_hline(
                y=target_price,
                line=dict(color='#4CAF50', width=2, dash='dot'),
                annotation_text=f"الهدف: {target_price:.2f}",
                annotation_position="right",
                row=1, col=1
            )
            
            # منطقة الهدف
            fig.add_hrect(
                y0=target_price * 0.98,
                y1=target_price * 1.02,
                fillcolor="rgba(76, 175, 80, 0.2)",
                line_width=0,
                row=1, col=1
            )
    
    # رسم حجم التداول
    colors = ['#26A69A' if c >= o else '#EF5350' 
              for c, o in zip(data['Close'], data['Open'])]
    
    fig.add_trace(
        go.Bar(
            x=data.index,
            y=data['Volume'],
            marker_color=colors,
            name='حجم التداول',
            showlegend=False
        ),
        row=2, col=1
    )
    
    # تحديث التخطيط
    fig.update_layout(
        title=dict(
            text=f'🐺 موجة وولف - {symbol_name}',
            font=dict(size=24, color='white'),
            x=0.5
        ),
        template='plotly_dark',
        height=800,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        xaxis_rangeslider_visible=False
    )
    
    fig.update_xaxes(title_text="التاريخ", row=2, col=1)
    fig.update_yaxes(title_text="السعر", row=1, col=1)
    fig.update_yaxes(title_text="الحجم", row=2, col=1)
    
    return fig


def scan_stocks(stocks_dict, timeframe='1d'):
    """فحص الأسهم للبحث عن موجات وولف"""
    results = []
    
    period = '1y' if timeframe == '1d' else '5y'
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    total_stocks = len(stocks_dict)
    
    for idx, (symbol, name) in enumerate(stocks_dict.items()):
        status_text.text(f"جاري فحص: {name} ({symbol})")
        progress_bar.progress((idx + 1) / total_stocks)
        
        try:
            data = get_stock_data(symbol, period=period, interval=timeframe)
            
            if data is not None and len(data) > 50:
                detector = WolfeWaveDetector(data)
                waves = detector.find_wolfe_waves('bullish')
                
                if waves:
                    wave = waves[0]
                    current_price = data['Close'].iloc[-1]
                    target = wave['target_price']
                    potential = ((target - current_price) / current_price) * 100
                    
                    results.append({
                        'الرمز': symbol,
                        'الاسم': name,
                        'السعر الحالي': round(current_price, 2),
                        'الهدف': round(target, 2),
                        'العائد المتوقع %': round(potential, 2),
                        'الفاصل': 'يومي' if timeframe == '1d' else 'أسبوعي',
                        'wave_info': wave,
                        'data': data
                    })
        except Exception as e:
            continue
    
    progress_bar.empty()
    status_text.empty()
    
    return pd.DataFrame(results)


def main():
    st.markdown('<h1 class="main-header">🐺 كاشف موجات وولف - السوق السعودي</h1>', 
                unsafe_allow_html=True)
    
    # الشريط الجانبي
    with st.sidebar:
        st.header("⚙️ الإعدادات")
        
        mode = st.radio(
            "اختر الوضع:",
            ["تحليل سهم محدد", "فحص جميع الأسهم"]
        )
        
        st.markdown("---")
        
        st.markdown("""
        ### 📚 عن موجة وولف
        
        موجة وولف هي نمط سعري يتكون من 5 نقاط:
        
        - **النقطة 1**: قاع أولي
        - **النقطة 2**: قمة أولى
        - **النقطة 3**: قاع ثاني (أعلى من 1)
        - **النقطة 4**: قمة ثانية (أقل من 2)
        - **النقطة 5**: قاع على امتداد خط 1-3
        
        **الهدف**: امتداد خط 1-4 من النقطة 5
        """)
        
        st.markdown("---")
        
        st.markdown("""
        ### 🎯 قواعد التداول
        
        1. انتظر تكوين النقطة 5
        2. ادخل عند الارتداد من خط 1-3
        3. ضع وقف الخسارة أسفل النقطة 5
        4. الهدف عند خط 2-4 الممتد
        """)
    
    if mode == "تحليل سهم محدد":
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            selected_stock = st.selectbox(
                "اختر السهم:",
                options=list(SAUDI_STOCKS.keys()),
                format_func=lambda x: f"{SAUDI_STOCKS[x]} ({x})"
            )
        
        with col2:
            timeframe = st.selectbox(
                "الفاصل الزمني:",
                options=['1d', '1wk'],
                format_func=lambda x: 'يومي' if x == '1d' else 'أسبوعي'
            )
        
        with col3:
            period = st.selectbox(
                "الفترة:",
                options=['6mo', '1y', '2y', '5y'],
                format_func=lambda x: {
                    '6mo': '6 أشهر',
                    '1y': 'سنة',
                    '2y': 'سنتين',
                    '5y': '5 سنوات'
                }[x],
                index=1
            )
        
        if st.button("🔍 تحليل السهم", use_container_width=True):
            with st.spinner("جاري تحليل السهم..."):
                data = get_stock_data(selected_stock, period=period, interval=timeframe)
                
                if data is not None and len(data) > 30:
                    detector = WolfeWaveDetector(data)
                    waves = detector.find_wolfe_waves('bullish')
                    
                    if waves:
                        wave = waves[0]
                        
                        st.markdown("""
                        <div class="success-box">
                            <h3>✅ تم اكتشاف موجة وولف صاعدة!</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # عرض تفاصيل الموجة
                        col1, col2, col3, col4 = st.columns(4)
                        
                        current_price = data['Close'].iloc[-1]
                        target = wave['target_price']
                        potential = ((target - current_price) / current_price) * 100
                        
                        with col1:
                            st.metric("السعر الحالي", f"{current_price:.2f}")
                        with col2:
                            st.metric("السعر المستهدف", f"{target:.2f}")
                        with col3:
                            st.metric("العائد المتوقع", f"{potential:.2f}%",
                                     delta=f"{potential:.2f}%")
                        with col4:
                            stop_loss = wave['points'][5][1] * 0.98
                            st.metric("وقف الخسارة", f"{stop_loss:.2f}")
                        
                        # رسم الموجة
                        fig = plot_wolfe_wave(data, wave, SAUDI_STOCKS[selected_stock])
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # عرض نقاط الموجة
                        st.subheader("📍 نقاط الموجة")
                        points_data = []
                        for i, (idx, val) in wave['points'].items():
                            if idx < len(data):
                                points_data.append({
                                    'النقطة': f'P{i}',
                                    'التاريخ': data.index[idx].strftime('%Y-%m-%d'),
                                    'السعر': round(val, 2)
                                })
                        
                        st.dataframe(pd.DataFrame(points_data), use_container_width=True)
                        
                    else:
                        st.markdown("""
                        <div class="warning-box">
                            <h3>⚠️ لم يتم اكتشاف موجة وولف صاعدة حالياً</h3>
                            <p>جرب تغيير الفاصل الزمني أو الفترة</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # عرض الرسم البياني العادي
                        fig = plot_wolfe_wave(data, None, SAUDI_STOCKS[selected_stock])
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    st.error("لا تتوفر بيانات كافية للتحليل")
    
    else:  # فحص جميع الأسهم
        st.subheader("🔎 فحص الأسهم للبحث عن موجات وولف الصاعدة")
        
        col1, col2 = st.columns(2)
        
        with col1:
            scan_daily = st.checkbox("الفاصل اليومي", value=True)
        with col2:
            scan_weekly = st.checkbox("الفاصل الأسبوعي", value=True)
        
        # اختيار الأسهم للفحص
        stock_selection = st.multiselect(
            "اختر الأسهم للفحص (اتركه فارغاً لفحص الجميع):",
            options=list(SAUDI_STOCKS.keys()),
            format_func=lambda x: f"{SAUDI_STOCKS[x]} ({x})"
        )
        
        if not stock_selection:
            stocks_to_scan = SAUDI_STOCKS
        else:
            stocks_to_scan = {k: SAUDI_STOCKS[k] for k in stock_selection}
        
        if st.button("🚀 بدء الفحص", use_container_width=True):
            all_results = pd.DataFrame()
            
            if scan_daily:
                st.subheader("📅 نتائج الفاصل اليومي")
                daily_results = scan_stocks(stocks_to_scan, '1d')
                if not daily_results.empty:
                    all_results = pd.concat([all_results, daily_results])
            
            if scan_weekly:
                st.subheader("📆 نتائج الفاصل الأسبوعي")
                weekly_results = scan_stocks(stocks_to_scan, '1wk')
                if not weekly_results.empty:
                    all_results = pd.concat([all_results, weekly_results])
            
            if not all_results.empty:
                # ترتيب حسب العائد المتوقع
                all_results = all_results.sort_values('العائد المتوقع %', ascending=False)
                
                st.markdown("""
                <div class="success-box">
                    <h3>✅ تم العثور على موجات وولف صاعدة!</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # عرض الجدول
                display_df = all_results[['الرمز', 'الاسم', 'السعر الحالي', 
                                          'الهدف', 'العائد المتوقع %', 'الفاصل']].copy()
                
                st.dataframe(
                    display_df.style.background_gradient(
                        subset=['العائد المتوقع %'],
                        cmap='RdYlGn'
                    ),
                    use_container_width=True,
                    hide_index=True
                )
                
                # عرض الرسوم البيانية للأسهم المكتشفة
                st.subheader("📊 الرسوم البيانية")
                
                for idx, row in all_results.iterrows():
                    with st.expander(f"📈 {row['الاسم']} ({row['الرمز']}) - {row['الفاصل']}"):
                        fig = plot_wolfe_wave(row['data'], row['wave_info'], row['الاسم'])
                        st.plotly_chart(fig, use_container_width=True)
                        
                        st.markdown(f"""
                        **السعر الحالي:** {row['السعر الحالي']} ريال
                        
                        **السعر المستهدف:** {row['الهدف']} ريال
                        
                        **العائد المتوقع:** {row['العائد المتوقع %']}%
                        """)
            else:
                st.markdown("""
                <div class="warning-box">
                    <h3>⚠️ لم يتم العثور على موجات وولف صاعدة</h3>
                    <p>جرب توسيع نطاق البحث أو انتظر تشكل أنماط جديدة</p>
                </div>
                """, unsafe_allow_html=True)
    
    # التذييل
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        <p>⚠️ تنبيه: هذه الأداة للأغراض التعليمية فقط وليست نصيحة استثمارية</p>
        <p>🐺 كاشف موجات وولف - السوق السعودي | 2024</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
