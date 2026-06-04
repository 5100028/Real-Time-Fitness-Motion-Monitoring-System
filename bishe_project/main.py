"""
AI 健身动作实时监测系统 — 主入口
"""
import sys
import os
import argparse

# 确保 bishe_project 的父目录在搜索路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_gui(args):
    """启动 PyQt5 图形界面模式"""
    from PyQt5.QtWidgets import QApplication
    from bishe_project.gui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # 全局暗色主题
    from PyQt5.QtGui import QPalette, QColor
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(30, 30, 30))
    palette.setColor(QPalette.WindowText, QColor(224, 224, 224))
    palette.setColor(QPalette.Base, QColor(45, 45, 45))
    palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
    palette.setColor(QPalette.Text, QColor(224, 224, 224))
    palette.setColor(QPalette.Button, QColor(53, 53, 53))
    palette.setColor(QPalette.ButtonText, QColor(224, 224, 224))
    palette.setColor(QPalette.Highlight, QColor(74, 158, 255))
    app.setPalette(palette)

    window = MainWindow(
        camera_index=args.camera,
        model_path=args.model,
    )
    window.show()
    sys.exit(app.exec_())


def run_console(args):
    """启动控制台模式（兼容原始 bishe.py 行为）"""
    import cv2
    import time
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    from bishe_project.core.pose_estimator import PoseEstimator
    from bishe_project.core.feature_extractor import extract_features, get_kp
    from bishe_project.core.exercise_identifier import identify_exercise
    from bishe_project.core.exercise_checker import ExerciseChecker
    from bishe_project.detection.person_tracker import PersonTracker
    from bishe_project.utils.voice_feedback import VoiceFeedback
    from bishe_project.utils.text_renderer import TextRenderer
    from bishe_project.utils.skeleton_drawer import SkeletonDrawer
    from bishe_project.utils.performance_monitor import PerformanceMonitor
    from bishe_project.config import EXERCISES, KP_NAMES

    device_info = 'cuda' if args.model.endswith('.pt') else 'cpu'
    print(f"使用设备: {device_info}")
    print("AI 健身动作实时监测系统 - 控制台模式")
    print("站在摄像头前开始运动，系统自动识别并纠错")
    print("按 Q 退出\n")

    estimator = PoseEstimator(args.model, conf=0.25)
    tracker = PersonTracker()
    voice = VoiceFeedback()
    text_renderer = TextRenderer()
    skeleton_drawer = SkeletonDrawer()
    perf = PerformanceMonitor()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print(f"错误: 无法打开摄像头 {args.camera}")
        return

    frame_count = 0
    while cap.isOpened():
        perf.start_frame()
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)

        persons = estimator.predict_with_tracking(frame)

        for person in persons:
            tid = person['track_id']
            kps = person['keypoints']
            ex_key, lines, score = tracker.update_person(tid, kps, voice, time.time())

            if kps:
                frame = skeleton_drawer.draw(frame, kps, score)
                text_list = []
                for i, pt in enumerate(kps):
                    if pt:
                        label = f"{i}:{KP_NAMES[i]}"
                        text_list.append((label, (pt[0] + 12, pt[1] - 15),
                                          skeleton_drawer.kp_colors[i]))
                if text_list:
                    frame = text_renderer.draw_texts(frame, text_list)

            if ex_key and lines:
                name = EXERCISES.get(ex_key, ex_key)
                text_list = [(f"动作: {name}", (20, 10), (0, 255, 0))]
                y = 50
                for text, color in lines:
                    text_list.append((text, (20, y), color))
                    y += 40
                frame = text_renderer.draw_texts(frame, text_list)

        if not persons:
            cv2.putText(frame, "No person detected", (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        tracker.cleanup()
        perf.end_frame()

        frame_count += 1
        if frame_count % 30 == 0:
            print(f"帧数: {frame_count}, 检测人数: {len(persons)}, {perf.get_summary()}")

        cv2.imshow("AI健身动作实时监测系统", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(
        description='AI 健身动作实时监测系统')
    parser.add_argument('--camera', type=int, default=0,
                        help='摄像头编号 (默认: 0)')
    parser.add_argument('--model', type=str, default='yolov8s-pose.pt',
                        help='YOLO 姿态估计模型路径 (默认: yolov8s-pose.pt)')
    parser.add_argument('--no-gui', action='store_true',
                        help='使用控制台模式（不启动图形界面）')
    args = parser.parse_args()

    if args.no_gui:
        run_console(args)
    else:
        run_gui(args)


if __name__ == '__main__':
    main()
