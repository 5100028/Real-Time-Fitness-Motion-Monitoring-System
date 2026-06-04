"""
特征提取 — 从 17 个关键点计算生物力学特征
"""
import numpy as np


def calc_angle(a, b, c):
    """计算三点角度：a-b-c，b 为顶点，返回角度（度）"""
    a, b, c = np.array(a, dtype=float), np.array(b, dtype=float), np.array(c, dtype=float)
    ba, bc = a - b, c - b
    n = np.linalg.norm(ba) * np.linalg.norm(bc)
    if n < 1e-6:
        return 180.0
    return np.degrees(np.arccos(np.clip(np.dot(ba, bc) / n, -1, 1)))


def get_kp(keypoints, idx):
    """安全获取关键点坐标，返回 (x, y) 或 None"""
    try:
        pt = keypoints[idx]
        if pt is None:
            return None
        x, y = int(pt[0]), int(pt[1])
        return (x, y) if (x > 0 or y > 0) else None
    except (IndexError, TypeError):
        return None


def extract_features(keypoints):
    """
    从 17 个关键点提取生物力学特征。
    keypoints: list of (x, y) or None
    返回: dict of features, or None if essential keypoints missing
    """
    pts = {}
    names = ['nose', 'l_eye', 'r_eye', 'l_ear', 'r_ear',
             'l_sh', 'r_sh', 'l_el', 'r_el', 'l_wr', 'r_wr',
             'l_hp', 'r_hp', 'l_kn', 'r_kn', 'l_an', 'r_an']
    for i, name in enumerate(names):
        pts[name] = get_kp(keypoints, i)

    def best(l, r):
        return pts[l] if pts[l] else pts[r]

    sh = best('l_sh', 'r_sh')
    el = best('l_el', 'r_el')
    hp = best('l_hp', 'r_hp')
    kn = best('l_kn', 'r_kn')
    an = best('l_an', 'r_an')

    if not all([sh, hp, kn, an]):
        return None

    f = {}

    # 肩宽（用于归一化距离特征，减少远近影响）
    shoulder_width = abs(pts['l_sh'][0] - pts['r_sh'][0]) if (pts['l_sh'] and pts['r_sh']) else 150
    shoulder_width = max(shoulder_width, 50)  # 防止除零
    f['shoulder_width'] = shoulder_width

    # 躯干倾斜度
    f['torso_tilt'] = abs(np.degrees(np.arctan2(abs(sh[0] - hp[0]), abs(sh[1] - hp[1]))))

    # 身体方向
    body_h = abs(sh[1] - an[1])
    body_w = abs(sh[0] - an[0])
    f['body_horizontal'] = body_w > body_h * 1.2
    f['body_lying'] = sh[1] > hp[1] + 60

    # 躯干是否直立（区分深蹲和硬拉）
    f['torso_upright'] = f['torso_tilt'] < 25

    # 膝盖角度
    l_kn_ag = calc_angle(pts['l_hp'], pts['l_kn'], pts['l_an']) if all([pts['l_hp'], pts['l_kn'], pts['l_an']]) else 180
    r_kn_ag = calc_angle(pts['r_hp'], pts['r_kn'], pts['r_an']) if all([pts['r_hp'], pts['r_kn'], pts['r_an']]) else 180
    f['knee_angle'] = min(l_kn_ag, r_kn_ag)
    f['knee_spread'] = abs(l_kn_ag - r_kn_ag)
    f['knees_bent'] = f['knee_angle'] < 150

    # 髋部角度
    l_hp_ag = calc_angle(pts['l_sh'], pts['l_hp'], pts['l_kn']) if all([pts['l_sh'], pts['l_hp'], pts['l_kn']]) else 180
    r_hp_ag = calc_angle(pts['r_sh'], pts['r_hp'], pts['r_kn']) if all([pts['r_sh'], pts['r_hp'], pts['r_kn']]) else 180
    f['hip_angle'] = min(l_hp_ag, r_hp_ag)

    # 肘部角度
    l_el_ag = calc_angle(pts['l_sh'], pts['l_el'], pts['l_wr']) if all([pts['l_sh'], pts['l_el'], pts['l_wr']]) else 180
    r_el_ag = calc_angle(pts['r_sh'], pts['r_el'], pts['r_wr']) if all([pts['r_sh'], pts['r_el'], pts['r_wr']]) else 180
    f['elbow_angle'] = min(l_el_ag, r_el_ag)
    f['elbows_bent'] = f['elbow_angle'] < 140
    f['elbows_deep_bent'] = f['elbow_angle'] < 100

    # 肘部位置
    if el:
        f['elbow_above_shoulder'] = el[1] < sh[1] - 20
        f['elbow_at_side'] = abs(el[1] - sh[1]) < 50
    else:
        f['elbow_above_shoulder'] = False
        f['elbow_at_side'] = True

    # 手腕是否高于肩膀（区分推举和弯举）
    wr = best('l_wr', 'r_wr')
    f['wrist_above_shoulder'] = wr is not None and wr[1] < sh[1] - 10

    # 距离特征（用肩宽归一化，值为肩宽的倍数）
    raw_hand_dist = abs(pts['l_wr'][0] - pts['r_wr'][0]) if (pts['l_wr'] and pts['r_wr']) else 0
    raw_foot_dist = abs(pts['l_an'][0] - pts['r_an'][0]) if (pts['l_an'] and pts['r_an']) else 0
    f['hand_dist'] = raw_hand_dist
    f['foot_dist'] = raw_foot_dist
    # 归一化版本（以肩宽为单位）
    f['hand_dist_ratio'] = raw_hand_dist / shoulder_width
    f['foot_dist_ratio'] = raw_foot_dist / shoulder_width

    # 脚踝间距（区分深蹲和箭步蹲）
    f['ankle_dist'] = raw_foot_dist

    # 膝高
    f['knee_lift'] = hp[1] - kn[1]
    f['body_forward'] = f['torso_tilt']

    return f
