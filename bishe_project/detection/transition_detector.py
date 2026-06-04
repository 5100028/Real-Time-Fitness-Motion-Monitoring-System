"""
动作切换检测器 — 当用户切换动作时，需要新动作稳定占比才确认切换
"""
from collections import deque, Counter

from bishe_project.config import TRANSITION_FRAMES, TRANSITION_MIN_RATIO


class TransitionDetector:
    def __init__(self, transition_frames=TRANSITION_FRAMES,
                 min_new_ratio=TRANSITION_MIN_RATIO):
        self.current_exercise = None
        self.transition_buffer = deque(maxlen=transition_frames)
        self.in_transition = False
        self.min_new_ratio = min_new_ratio

    def update(self, candidate_exercise):
        """
        输入当前帧的候选动作，返回确认后的动作。
        只有当新动作在缓冲区占比超过阈值时才切换。
        """
        self.transition_buffer.append(candidate_exercise)

        if len(self.transition_buffer) < 3:
            return self.current_exercise

        counter = Counter(self.transition_buffer)
        best, count = counter.most_common(1)[0]
        ratio = count / len(self.transition_buffer)

        if self.in_transition:
            # 正在切换中，等待新动作稳定
            if ratio >= self.min_new_ratio and best != self.current_exercise:
                self.current_exercise = best
                self.in_transition = False
        else:
            # 正常状态，检测是否需要切换
            if candidate_exercise != self.current_exercise and candidate_exercise is not None:
                self.in_transition = True

        return self.current_exercise

    def reset(self):
        self.current_exercise = None
        self.transition_buffer.clear()
        self.in_transition = False
