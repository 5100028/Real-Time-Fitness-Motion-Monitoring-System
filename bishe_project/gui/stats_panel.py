"""
实时统计面板 — 显示当前动作、计数、角度、FPS 等信息
"""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor, QPainter, QBrush
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame, QHBoxLayout
)

from bishe_project.config import EXERCISES


class StatusDot(QWidget):
    """状态指示灯：绿色=有人，红色=没人"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(20, 20)
        self._detected = False

    def set_detected(self, detected):
        self._detected = detected
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        color = QColor(0, 200, 0) if self._detected else QColor(200, 0, 0)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(2, 2, 16, 16)


class StatsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QWidget { background-color: #2b2b2b; color: #e0e0e0; }
            QLabel { padding: 2px; }
        """)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        # ---- 有人/没人状态 ----
        status_layout = QHBoxLayout()
        self.status_dot = StatusDot()
        self.status_label = QLabel("未检测到人")
        self.status_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        status_layout.addWidget(self.status_dot)
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        layout.addLayout(status_layout)

        layout.addWidget(self._separator())

        # ---- 当前动作 ----
        self.exercise_label = self._big_label("识别中...")
        layout.addWidget(QLabel("当前动作"))
        layout.addWidget(self.exercise_label)

        # ---- 状态 ----
        self.state_label = self._big_label("--")
        layout.addWidget(QLabel("状态"))
        layout.addWidget(self.state_label)

        # ---- 计数 ----
        self.count_label = self._big_label("0")
        layout.addWidget(QLabel("计数"))
        layout.addWidget(self.count_label)

        layout.addWidget(self._separator())

        # ---- 关节角度 ----
        self.angle_label = QLabel("--")
        self.angle_label.setFont(QFont("Consolas", 11))
        layout.addWidget(QLabel("关节角度"))
        layout.addWidget(self.angle_label)

        # ---- 姿势评分 ----
        self.score_label = QLabel("--")
        self.score_label.setFont(QFont("Microsoft YaHei", 11))
        layout.addWidget(QLabel("姿势评分"))
        layout.addWidget(self.score_label)

        layout.addWidget(self._separator())

        # ---- FPS ----
        self.fps_label = QLabel("FPS: --")
        self.fps_label.setFont(QFont("Consolas", 10))
        layout.addWidget(self.fps_label)

        # ---- 多人信息 ----
        self.multi_label = QLabel("")
        self.multi_label.setFont(QFont("Microsoft YaHei", 10))
        layout.addWidget(self.multi_label)

        layout.addStretch()

    def _big_label(self, text):
        label = QLabel(text)
        label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        label.setStyleSheet("color: #00cc66;")
        return label

    def _separator(self):
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #444;")
        return line

    def update_stats(self, metadata):
        """
        更新面板数据。
        metadata: dict with keys:
            - detected: bool
            - exercise_name: str
            - state: str
            - count: int
            - angle_text: str
            - form_score: float (0~1)
            - fps: float
            - person_count: int
        """
        detected = metadata.get('detected', False)
        self.status_dot.set_detected(detected)
        self.status_label.setText("有人" if detected else "未检测到人")
        self.status_label.setStyleSheet(
            "color: #00cc66;" if detected else "color: #cc4444;")

        self.exercise_label.setText(metadata.get('exercise_name', '识别中...'))
        self.state_label.setText(metadata.get('state', '--'))
        self.count_label.setText(str(metadata.get('count', 0)))

        self.angle_label.setText(metadata.get('angle_text', '--'))

        score = metadata.get('form_score', 0.0)
        if score >= 0.8:
            score_text = f"优秀 ({score:.0%})"
            score_color = "#00cc66"
        elif score >= 0.6:
            score_text = f"良好 ({score:.0%})"
            score_color = "#cccc00"
        else:
            score_text = f"需改进 ({score:.0%})"
            score_color = "#cc4444"
        self.score_label.setText(score_text)
        self.score_label.setStyleSheet(f"color: {score_color};")

        self.fps_label.setText(f"FPS: {metadata.get('fps', 0):.0f}")

        pc = metadata.get('person_count', 0)
        self.multi_label.setText(f"检测到 {pc} 人" if pc > 1 else "")
