
"""
Wolfe Wave Detection Algorithm
كشف موجات وولف الصاعدة والهابطة
"""

import numpy as np
import pandas as pd
from scipy.signal import argrelextrema


class WolfeWaveDetector:
    """كاشف موجات وولف"""

    def __init__(self, order=10, tolerance=0.02):
        """
        order: عدد الشموع للبحث عن القمم والقيعان
        tolerance: نسبة التسامح في الزوايا والخطوط
        """
        self.order = order
        self.tolerance = tolerance

    def find_pivots(self, df, order=None):
        """إيجاد القمم والقيعان"""
        if order is None:
            order = self.order

        highs = df['High'].values
        lows = df['Low'].values
        close = df['Close'].values

        # إيجاد القمم المحلية
        high_idx = argrelextrema(highs, np.greater_equal, order=order)[0]
        # إيجاد القيعان المحلية
        low_idx = argrelextrema(lows, np.less_equal, order=order)[0]

        pivots_high = [(i, highs[i], 'high') for i in high_idx]
        pivots_low = [(i, lows[i], 'low') for i in low_idx]

        # دمج وترتيب
        all_pivots = sorted(pivots_high + pivots_low, key=lambda x: x[0])

        return all_pivots, pivots_high, pivots_low

    def _line_equation(self, x1, y1, x2, y2):
        """حساب معادلة الخط المار بنقطتين"""
        if x2 == x1:
            return 0, y1
        slope = (y2 - y1) / (x2 - x1)
        intercept = y1 - slope * x1
        return slope, intercept

    def _point_on_line(self, x, slope, intercept):
        """حساب قيمة y على الخط عند x"""
        return slope * x + intercept

    def _check_tolerance(self, actual, expected, tol=None):
        """التحقق من أن القيمة ضمن نطاق التسامح"""
        if tol is None:
            tol = self.tolerance
        if expected == 0:
            return abs(actual) < tol
        return abs(actual - expected) / abs(expected) <= tol

    def detect_bullish_wolfe(self, df, order=None):
        """
        كشف موجة وولف الصاعدة (Bullish Wolfe Wave)

        النقاط:
        1 - قاع
        2 - قمة
        3 - قاع (أعلى من 1)
        4 - قمة (أقل من 2) - لكن بعض التعريفات تختلف
        5 - قاع (على خط 1-3 أو أسفله) - نقطة الدخول

        الشروط:
        - النقاط 1,3,5 قيعان متناقصة أو على خط واحد
        - النقاط 2,4 قمم
        - خط الهدف يمر من 1 إلى 4
        """
        if order is None:
            order = self.order

        all_pivots, pivots_high, pivots_low = self.find_pivots(df, order)

        waves = []
        lows = pivots_low
        highs = pivots_high

        if len(lows) < 3 or len(highs) < 2:
            return waves

        # البحث عن أنماط وولف الصاعدة
        for i in range(len(lows) - 2):
            for j in range(len(highs) - 1):
                # النقطة 1 (قاع)
                p1_idx, p1_val, _ = lows[i]

                # النقطة 2 (قمة) - يجب أن تكون بعد النقطة 1
                p2_idx, p2_val, _ = highs[j]
                if p2_idx <= p1_idx:
                    continue

                # النقطة 3 (قاع) - يجب أن تكون بعد النقطة 2
                p3_idx, p3_val, _ = lows[i + 1]
                if p3_idx <= p2_idx:
                    continue

                # النقطة 3 يجب أن تكون أعلى من النقطة 1 (صاعدة)
                # أو أقل (حسب التعريف الكلاسيكي)
                # في التعريف الكلاسيكي: 3 أقل من 1

                # النقطة 4 (قمة) - بعد النقطة 3
                p4_idx, p4_val, _ = highs[j + 1]
                if p4_idx <= p3_idx:
                    continue

                # النقطة 4 يجب أن تكون بين النقطة 1 والنقطة 2 في القيمة
                if not (p1_val < p4_val < p2_val):
                    # تخفيف الشرط
                    if p4_val >= p2_val:
                        continue

                # النقطة 5 (قاع) - بعد النقطة 4
                for k in range(i + 2, len(lows)):
                    p5_idx, p5_val, _ = lows[k]
                    if p5_idx <= p4_idx:
                        continue

                    # خط 1-3
                    slope_13, intercept_13 = self._line_equation
