"""
性能监控 — FPS 和推理延迟统计
"""
import time
from collections import deque

import numpy as np


class PerformanceMonitor:
    def __init__(self, window=30):
        self.frame_times = deque(maxlen=window)
        self.inference_times = deque(maxlen=window)
        self._last_frame_time = None

    def start_frame(self):
        """标记帧开始时间"""
        self._last_frame_time = time.time()

    def end_frame(self):
        """标记帧结束，计算帧耗时"""
        if self._last_frame_time is not None:
            elapsed = (time.time() - self._last_frame_time) * 1000  # ms
            self.frame_times.append(elapsed)

    def record_inference(self, ms):
        """记录推理耗时（ms）"""
        self.inference_times.append(ms)

    @property
    def fps(self):
        if not self.frame_times:
            return 0.0
        mean_ms = np.mean(self.frame_times)
        return 1000.0 / mean_ms if mean_ms > 0 else 0.0

    @property
    def avg_inference_ms(self):
        if not self.inference_times:
            return 0.0
        return float(np.mean(self.inference_times))

    def get_summary(self):
        return f"FPS: {self.fps:.0f} | 推理: {self.avg_inference_ms:.0f}ms"
