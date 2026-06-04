"""
中文文字渲染 — 用 PIL 绘制中文，解决 OpenCV putText 不支持中文的问题
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


class TextRenderer:
    def __init__(self, font_size=24):
        self.font = self._load_font(font_size)

    @staticmethod
    def _load_font(size):
        for name in ["msyh.ttc", "simhei.ttf", "simsun.ttc"]:
            try:
                return ImageFont.truetype(name, size)
            except (IOError, OSError):
                continue
        return ImageFont.load_default()

    def draw_texts(self, frame, text_list):
        """
        批量绘制中文文字，每帧只做一次 PIL 转换。
        text_list: [(text, (x, y), (r, g, b)), ...]
        """
        if not text_list:
            return frame
        pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(pil_img)
        h, w = frame.shape[:2]
        for text, pos, color in text_list:
            x, y = int(pos[0]), int(pos[1])
            if 0 <= x < w and 0 <= y < h:
                draw.text((x, y), text, font=self.font, fill=color)
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
