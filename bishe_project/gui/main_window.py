"""
主窗口 — 集成视频显示、统计面板、训练历史、推理线程
"""
import time
import cv2
import numpy as np
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QStatusBar, QLabel, QSplitter
)

from bishe_project.config import EXERCISES, KP_NAMES, WINDOW_TITLE
from bishe_project.core.pose_estimator import PoseEstimator
from bishe_project.core.feature_extractor import get_kp
from bishe_project.detection.person_tracker import PersonTracker
from bishe_project.gui.video_widget import VideoWidget
from bishe_project.gui.stats_panel import StatsPanel
from bishe_project.gui.history_panel import HistoryPanel
from bishe_project.utils.text_renderer import TextRenderer
from bishe_project.utils.skeleton_drawer import SkeletonDrawer
from bishe_project.utils.performance_monitor import PerformanceMonitor
from bishe_project.utils.voice_feedback import VoiceFeedback


class InferenceThread(QThread):
    """推理线程：读取摄像头帧，执行姿态估计和动作识别，通过信号发送结果到 GUI"""
    frame_ready = pyqtSignal(object, dict)
    # frame: np.ndarray (BGR), metadata: dict

    def __init__(self, pose_estimator, camera_index=0, parent=None):
        super().__init__(parent)
        self.pose_estimator = pose_estimator
        self.camera_index = camera_index
        self.running = False
        self.tracker = PersonTracker()
        self.voice = VoiceFeedback()
        self.text_renderer = TextRenderer()
        self.skeleton_drawer = SkeletonDrawer()
        self.perf_monitor = PerformanceMonitor()
        self._prev_counts = {}

    def run(self):
        self.running = True
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            print(f"错误: 无法打开摄像头 {self.camera_index}")
            return
        print(f"摄像头 {self.camera_index} 已打开, 分辨率: {int(cap.get(3))}x{int(cap.get(4))}")

        frame_count = 0
        while self.running:
            self.perf_monitor.start_frame()
            ret, frame = cap.read()
            if not ret:
                print("错误: 无法读取画面")
                break
            frame_count += 1
            if frame_count <= 3:
                print(f"第 {frame_count} 帧, 尺寸: {frame.shape}")
            frame = cv2.flip(frame, 1)

            # 推理
            t0 = time.time()
            persons = self.pose_estimator.predict_with_tracking(frame)
            inference_ms = (time.time() - t0) * 1000
            self.perf_monitor.record_inference(inference_ms)

            # 处理每个人
            primary_exercise = None
            primary_lines = []
            primary_score = 0.0
            primary_keypoints = None

            for person in persons:
                tid = person['track_id']
                kps = person['keypoints']
                ex_key, lines, score = self.tracker.update_person(
                    tid, kps, self.voice, time.time())

                # 用第一个人作为主要显示
                if primary_exercise is None:
                    primary_exercise = ex_key
                    primary_lines = lines
                    primary_score = score
                    primary_keypoints = kps

                # 绘制该人的骨架
                if kps:
                    frame = self.skeleton_drawer.draw(frame, kps, score)

                    # 绘制关键点标签
                    text_list = []
                    for i, pt in enumerate(kps):
                        if pt:
                            label = f"{KP_NAMES[i]}"
                            text_list.append((label, (pt[0] + 12, pt[1] - 15),
                                              self.skeleton_drawer.kp_colors[i]))
                    if text_list:
                        frame = self.text_renderer.draw_texts(frame, text_list)

                    # 显示该人的动作和计数
                    if ex_key:
                        exercise_name = EXERCISES.get(ex_key, '')
                        checker = self.tracker.persons.get(tid)
                        if checker:
                            count = checker.checker.counts.get(ex_key, 0)
                            info_text = f"{exercise_name} x{count}"
                            # 在人体上方显示
                            nose = get_kp(kps, 0)
                            sh_l = get_kp(kps, 5)
                            sh_r = get_kp(kps, 6)
                            head_pt = nose or sh_l or sh_r
                            if head_pt:
                                frame = self.text_renderer.draw_texts(
                                    frame, [(info_text,
                                             (head_pt[0] - 40, head_pt[1] - 40),
                                             (0, 255, 0))])

            # 没检测到人的提示
            if not persons:
                cv2.putText(frame, "No person detected", (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            # 定期清理超时的人
            self.tracker.cleanup()

            # 构建元数据
            checker_obj = None
            if primary_exercise and self.tracker.persons:
                first_person = list(self.tracker.persons.values())[0]
                checker_obj = first_person.checker

            angle_text = ""
            if primary_lines:
                angle_text = " | ".join(t for t, _ in primary_lines[:2])

            count = 0
            if checker_obj and primary_exercise:
                count = checker_obj.counts.get(primary_exercise, 0)

            metadata = {
                'detected': len(persons) > 0,
                'exercise_name': EXERCISES.get(primary_exercise, "识别中...") if primary_exercise else "识别中...",
                'exercise_key': primary_exercise,
                'state': primary_lines[0][0] if primary_lines else "--",
                'count': count,
                'angle_text': angle_text,
                'form_score': primary_score,
                'fps': self.perf_monitor.fps,
                'person_count': len(persons),
            }

            self.perf_monitor.end_frame()
            self.frame_ready.emit(frame, metadata)

        cap.release()

    def stop(self):
        self.running = False
        self.wait()


class MainWindow(QMainWindow):
    def __init__(self, camera_index=0, model_path='yolov8s-pose.pt'):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        self.setMinimumSize(1200, 700)
        self.setStyleSheet("QMainWindow { background-color: #1e1e1e; }")

        # 初始化推理线程
        self.pose_estimator = PoseEstimator(model_path)
        self.inference_thread = InferenceThread(
            self.pose_estimator, camera_index)

        self._init_ui()
        self._connect_signals()

        # 启动推理
        self.inference_thread.start()
        self._start_time = time.time()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 用 QSplitter 实现可拖拽分栏
        splitter = QSplitter(Qt.Horizontal)

        # ---- 左侧：视频 ----
        self.video_widget = VideoWidget()
        splitter.addWidget(self.video_widget)

        # ---- 右侧：统计 + 历史 ----
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.stats_panel = StatsPanel()
        self.history_panel = HistoryPanel(on_report_callback=self._generate_report)

        right_layout.addWidget(self.stats_panel, 4)
        right_layout.addWidget(self.history_panel, 6)

        splitter.addWidget(right_panel)
        splitter.setSizes([700, 500])

        main_layout.addWidget(splitter)

        # ---- 状态栏 ----
        self.statusBar().setStyleSheet(
            "background-color: #333; color: #aaa; font-size: 12px;")
        self.status_label = QLabel("就绪")
        self.statusBar().addPermanentWidget(self.status_label)
        self.time_label = QLabel("训练时间: 0:00")
        self.statusBar().addPermanentWidget(self.time_label)

    def _connect_signals(self):
        self.inference_thread.frame_ready.connect(self._on_frame_ready)

    def _on_frame_ready(self, frame, metadata):
        """接收推理线程的帧和数据，更新界面"""
        self.video_widget.update_frame(frame)
        self.stats_panel.update_stats(metadata)

        # 更新训练历史
        ex_key = metadata.get('exercise_key')
        count = metadata.get('count', 0)
        score = metadata.get('form_score', 0.0)
        if ex_key:
            self.history_panel.update_live(ex_key, count, score)

        # 更新训练时间
        elapsed = int(time.time() - self._start_time)
        m, s = divmod(elapsed, 60)
        h, m = divmod(m, 60)
        if h > 0:
            self.time_label.setText(f"训练时间: {h}:{m:02d}:{s:02d}")
        else:
            self.time_label.setText(f"训练时间: {m}:{s:02d}")

        self.status_label.setText(
            f"FPS: {metadata.get('fps', 0):.0f} | "
            f"检测: {metadata.get('person_count', 0)}人")

    def _generate_report(self):
        """生成训练报告"""
        from bishe_project.data.report_generator import ReportGenerator
        records = self.history_panel.get_all_records()
        if not records:
            self.statusBar().showMessage("暂无训练数据，无法生成报告", 3000)
            return
        elapsed = int(time.time() - self._start_time)
        gen = ReportGenerator()
        path = gen.generate_session_report(records, elapsed)
        self.statusBar().showMessage(f"报告已保存: {path}", 5000)

    def closeEvent(self, event):
        """关闭窗口时停止推理线程"""
        self.inference_thread.stop()
        event.accept()
