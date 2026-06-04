"""
多人跟踪器 — 为每个检测到的人维护独立的状态
"""
import time

from bishe_project.core.exercise_checker import ExerciseChecker
from bishe_project.core.exercise_identifier import identify_exercise
from bishe_project.core.feature_extractor import extract_features
from bishe_project.detection.temporal_smoother import TemporalSmoother
from bishe_project.detection.transition_detector import TransitionDetector


class PersonState:
    """单个人的完整检测状态"""

    def __init__(self, track_id):
        self.track_id = track_id
        self.checker = ExerciseChecker()
        self.smoother = TemporalSmoother()
        self.transition = TransitionDetector()
        self.last_seen = time.time()
        self.current_exercise = None
        self.checker_lines = []

    def update(self, keypoints, voice=None, timestamp=None):
        """
        更新该人的检测状态。
        返回: (exercise_key, checker_lines, form_score)
        """
        ts = timestamp or time.time()
        self.last_seen = ts

        # 提取特征
        features = extract_features(keypoints)
        if features is None:
            return None, [], 0.0

        # 识别动作
        raw_exercise = identify_exercise(features)

        # 时间平滑
        self.smoother.update(raw_exercise)
        smoothed = self.smoother.get_smoothed()

        # 切换检测
        confirmed = self.transition.update(smoothed)

        # 如果动作变了，重置 checker
        if confirmed and confirmed != self.current_exercise:
            self.checker.reset()
            self.current_exercise = confirmed

        # 执行动作检测（计数+纠错）
        lines = self.checker.process(confirmed, features, voice, ts)
        self.checker_lines = lines

        return confirmed, lines, self.checker.form_score


class PersonTracker:
    """管理多个人的检测状态"""

    def __init__(self, timeout=5.0):
        self.persons = {}  # track_id -> PersonState
        self.timeout = timeout  # 超时移除（秒）

    def update_person(self, track_id, keypoints, voice=None, timestamp=None):
        """
        更新指定人的状态。如果该人不存在则自动创建。
        返回: (exercise_key, checker_lines, form_score)
        """
        if track_id not in self.persons:
            self.persons[track_id] = PersonState(track_id)
        return self.persons[track_id].update(keypoints, voice, timestamp)

    def cleanup(self):
        """移除超时的人"""
        now = time.time()
        expired = [tid for tid, ps in self.persons.items()
                   if now - ps.last_seen > self.timeout]
        for tid in expired:
            del self.persons[tid]

    def get_person_count(self):
        """当前跟踪的人数"""
        return len(self.persons)

    def get_all_summaries(self):
        """获取所有人的训练摘要"""
        summaries = []
        for tid, ps in self.persons.items():
            summaries.append({
                'track_id': tid,
                'exercise': ps.current_exercise,
                'reps': ps.checker.get_total_reps(),
                'summary': ps.checker.get_exercise_summary(),
                'form_score': ps.checker.form_score,
            })
        return summaries
