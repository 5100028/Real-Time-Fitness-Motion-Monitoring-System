"""
时间平滑器 — 滑动窗口多数投票，消除动作识别闪烁
"""
from collections import deque, Counter

from bishe_project.config import SMOOTHER_WINDOW_SIZE, SMOOTHER_MIN_CONFIDENCE


class TemporalSmoother:
    def __init__(self, window_size=SMOOTHER_WINDOW_SIZE,
                 min_confidence=SMOOTHER_MIN_CONFIDENCE):
        self.window = deque(maxlen=window_size)
        self.min_confidence = min_confidence

    def update(self, exercise_key):
        """添加一帧的识别结果"""
        self.window.append(exercise_key)

    def get_smoothed(self):
        """
        返回窗口内出现最多的动作，前提是占比 >= min_confidence。
        返回: exercise key 或 None
        """
        if not self.window:
            return None
        counter = Counter(self.window)
        best, count = counter.most_common(1)[0]
        if count / len(self.window) >= self.min_confidence:
            return best
        return None

    def reset(self):
        self.window.clear()
