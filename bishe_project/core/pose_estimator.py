"""
姿态估计器 — 封装 YOLO 模型，支持单帧推理和多人跟踪
"""
import torch
from ultralytics import YOLO

# 左右关键点交换对（摄像头镜像后需要交换）
# COCO 顺序: 0鼻 1左眼 2右眼 3左耳 4右耳 5左肩 6右肩 7左肘 8右肘
#            9左腕 10右腕 11左髋 12右髋 13左膝 14右膝 15左踝 16右踝
_SWAP_PAIRS = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12), (13, 14), (15, 16)]


def _swap_left_right(keypoints):
    """交换关键点中的左右标签，用于摄像头镜像校正"""
    kps = list(keypoints)
    for l, r in _SWAP_PAIRS:
        kps[l], kps[r] = kps[r], kps[l]
    return kps


class PoseEstimator:
    def __init__(self, model_path='yolov8s-pose.pt', device=None, conf=0.5):
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.conf = conf
        self.model = YOLO(model_path)
        self.model.to(self.device)
        self._tracking_available = True  # 启动后根据实际情况降级

    def predict(self, frame):
        """
        单帧推理（不带跟踪）。
        返回: list of dict，每个 dict 包含:
            - track_id: int (无跟踪时为序号)
            - keypoints: list of (x, y) or None, 长度 17
            - confidence: float
        """
        results = self.model(frame, verbose=False, conf=self.conf)
        persons = []
        for idx, r in enumerate(results):
            if r.keypoints is None or r.keypoints.xy is None:
                continue
            for i in range(r.keypoints.xy.shape[0]):
                kp_tensor = r.keypoints.xy[i]  # shape: (17, 2)
                kps = []
                for j in range(kp_tensor.shape[0]):
                    x, y = int(kp_tensor[j][0]), int(kp_tensor[j][1])
                    kps.append((x, y) if (x > 0 or y > 0) else None)
                # 镜像校正：交换左右关键点
                kps = _swap_left_right(kps)
                # 计算置信度
                conf_val = 0.0
                if r.boxes is not None and i < len(r.boxes.conf):
                    conf_val = float(r.boxes.conf[i])
                persons.append({
                    'track_id': idx,
                    'keypoints': kps,
                    'confidence': conf_val,
                })
        return persons

    def predict_with_tracking(self, frame):
        """
        带跟踪的推理，每人有持久 ID。
        如果跟踪不可用（缺少 lap 等依赖），自动降级为普通推理。
        返回: list of dict，同 predict()。
        """
        if not self._tracking_available:
            return self.predict(frame)
        try:
            results = self.model.track(frame, persist=True, verbose=False, conf=self.conf)
        except Exception as e:
            print(f"跟踪模式不可用({e})，降级为普通推理模式")
            self._tracking_available = False
            return self.predict(frame)
        persons = []
        for r in results:
            if r.keypoints is None or r.keypoints.xy is None:
                continue
            # 获取 track_ids
            track_ids = None
            if r.boxes is not None and r.boxes.id is not None:
                track_ids = r.boxes.id.int().tolist()
            for i in range(r.keypoints.xy.shape[0]):
                kp_tensor = r.keypoints.xy[i]
                kps = []
                for j in range(kp_tensor.shape[0]):
                    x, y = int(kp_tensor[j][0]), int(kp_tensor[j][1])
                    kps.append((x, y) if (x > 0 or y > 0) else None)
                # 镜像校正：交换左右关键点
                kps = _swap_left_right(kps)
                tid = track_ids[i] if track_ids and i < len(track_ids) else i
                conf_val = 0.0
                if r.boxes is not None and r.boxes.conf is not None and i < len(r.boxes.conf):
                    conf_val = float(r.boxes.conf[i])
                persons.append({
                    'track_id': tid,
                    'keypoints': kps,
                    'confidence': conf_val,
                })
        return persons
