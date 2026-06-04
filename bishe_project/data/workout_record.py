"""
训练记录数据模型
"""
import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class ExerciseRecord:
    """单个动作的训练记录"""
    exercise_key: str
    exercise_name: str
    rep_count: int
    form_score: float
    timestamp: float = field(default_factory=time.time)


@dataclass
class WorkoutSession:
    """一次训练会话"""
    session_id: str
    start_time: float
    end_time: float = 0.0
    exercises: List[ExerciseRecord] = field(default_factory=list)

    @property
    def duration_seconds(self):
        end = self.end_time or time.time()
        return end - self.start_time

    @property
    def total_reps(self):
        return sum(e.rep_count for e in self.exercises)

    @property
    def avg_form_score(self):
        if not self.exercises:
            return 0.0
        return sum(e.form_score for e in self.exercises) / len(self.exercises)

    def add_exercise(self, exercise_key, exercise_name, rep_count, form_score):
        self.exercises.append(ExerciseRecord(
            exercise_key=exercise_key,
            exercise_name=exercise_name,
            rep_count=rep_count,
            form_score=form_score,
        ))
