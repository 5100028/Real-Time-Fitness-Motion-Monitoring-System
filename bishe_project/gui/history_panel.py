"""
训练历史面板 — 显示本次训练的所有动作记录
"""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QPushButton
)

from bishe_project.config import EXERCISES


class HistoryPanel(QWidget):
    def __init__(self, on_report_callback=None, parent=None):
        super().__init__(parent)
        self.on_report_callback = on_report_callback
        self.setStyleSheet("""
            QWidget { background-color: #2b2b2b; color: #e0e0e0; }
            QTableWidget {
                background-color: #333;
                alternate-background-color: #3a3a3a;
                border: 1px solid #444;
                gridline-color: #444;
            }
            QTableWidget::item { padding: 4px; }
            QHeaderView::section {
                background-color: #404040;
                color: #e0e0e0;
                padding: 4px;
                border: 1px solid #444;
            }
        """)
        self._init_ui()
        self.records = []  # [(exercise_name, count, form_score, timestamp)]

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        title = QLabel("本次训练记录")
        title.setFont(QFont("Microsoft YaHei", 13, QFont.Bold))
        layout.addWidget(title)

        # ---- 训练统计摘要 ----
        self.summary_label = QLabel("暂无训练数据")
        self.summary_label.setFont(QFont("Microsoft YaHei", 10))
        self.summary_label.setStyleSheet("color: #aaa;")
        layout.addWidget(self.summary_label)

        # ---- 记录表格 ----
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["动作", "次数", "评分", "状态"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        # ---- 生成报告按钮 ----
        self.report_btn = QPushButton("生成训练报告")
        self.report_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a9eff;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #3a8eef; }
            QPushButton:pressed { background-color: #2a7edf; }
        """)
        if self.on_report_callback:
            self.report_btn.clicked.connect(self.on_report_callback)
        layout.addWidget(self.report_btn)

    def add_record(self, exercise_key, count, form_score, timestamp):
        """添加一条训练记录"""
        import time
        exercise_name = EXERCISES.get(exercise_key, exercise_key)
        ts = timestamp or time.time()
        self.records.append((exercise_name, count, form_score, ts))
        self._refresh_table()

    def update_live(self, exercise_key, count, form_score):
        """实时更新当前动作（不新增记录，只更新最后一行或临时显示）"""
        if not exercise_key:
            return
        exercise_name = EXERCISES.get(exercise_key, exercise_key)

        # 如果表格为空或最后一行不是这个动作，添加新行
        row_count = self.table.rowCount()
        if row_count == 0 or self.table.item(row_count - 1, 0).text() != exercise_name:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(exercise_name))
            self.table.setItem(row, 1, QTableWidgetItem(str(count)))
            self.table.setItem(row, 2, QTableWidgetItem(self._score_text(form_score)))
            self.table.setItem(row, 3, QTableWidgetItem(self._state_text(form_score)))
        else:
            # 更新最后一行
            row = row_count - 1
            self.table.setItem(row, 1, QTableWidgetItem(str(count)))
            self.table.setItem(row, 2, QTableWidgetItem(self._score_text(form_score)))
            self.table.setItem(row, 3, QTableWidgetItem(self._state_text(form_score)))

        self._update_summary()

    def _refresh_table(self):
        self.table.setRowCount(0)
        for name, count, score, ts in self.records:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(str(count)))
            self.table.setItem(row, 2, QTableWidgetItem(self._score_text(score)))
            self.table.setItem(row, 3, QTableWidgetItem(self._state_text(score)))
        self._update_summary()

    def _update_summary(self):
        total = sum(r[1] for r in self.records) if self.records else 0
        exercises = len(set(r[0] for r in self.records)) if self.records else 0
        self.summary_label.setText(
            f"共 {exercises} 种动作，{total} 次重复")

    @staticmethod
    def _score_text(score):
        if score >= 0.8:
            return "优秀"
        elif score >= 0.6:
            return "良好"
        else:
            return "需改进"

    @staticmethod
    def _state_text(score):
        if score >= 0.8:
            return "✓"
        elif score >= 0.6:
            return "△"
        else:
            return "✗"

    def clear(self):
        self.table.setRowCount(0)
        self.records.clear()
        self.summary_label.setText("暂无训练数据")

    def get_all_records(self):
        return self.records.copy()
