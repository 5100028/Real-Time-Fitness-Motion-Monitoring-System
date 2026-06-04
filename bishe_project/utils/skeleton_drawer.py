"""
骨架绘制 — 根据姿势质量变色的骨架和关键点可视化
"""
import cv2
import numpy as np
from bishe_project.config import SKELETON, KP_COLORS


def quality_to_color(score):
    """将 0~1 的质量分数映射为 BGR 颜色：绿(好) → 黄(中) → 红(差)"""
    score = np.clip(score, 0.0, 1.0)
    if score >= 0.7:
        # 绿色范围
        t = (score - 0.7) / 0.3
        return (0, int(180 + 75 * t), int(255 * (1 - t)))
    elif score >= 0.4:
        # 黄色范围
        t = (score - 0.4) / 0.3
        return (0, int(180 * t + 180 * (1 - t)), 255)
    else:
        # 红色范围
        t = score / 0.4
        return (0, 0, int(255 * t + 255 * (1 - t)))


class SkeletonDrawer:
    def __init__(self):
        self.kp_colors = KP_COLORS
        self.skeleton = SKELETON

    def draw(self, frame, keypoints, form_quality=None):
        """
        绘制骨架和关键点。
        keypoints: list of (x, y) or None, 长度 17
        form_quality: float 0~1，用于骨架变色；None 则用默认绿色
        """
        pts = keypoints

        # 画骨架线
        line_color = quality_to_color(form_quality) if form_quality is not None else (0, 255, 0)
        for a, b in self.skeleton:
            if pts[a] and pts[b]:
                cv2.line(frame, pts[a], pts[b], line_color, 2)

        # 画关键点
        for i, pt in enumerate(pts):
            if pt:
                cv2.circle(frame, pt, 7, self.kp_colors[i], -1)
                cv2.circle(frame, pt, 9, (0, 0, 0), 1)

        return frame
