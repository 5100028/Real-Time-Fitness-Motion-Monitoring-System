"""
动作识别 — 基于评分机制的多动作分类（增强版）
增加负分机制、互斥规则、归一化距离特征
"""
from bishe_project.config import EXERCISES


def identify_exercise(features):
    """
    根据生物力学特征识别当前动作。
    返回: exercise key (str) 或 None
    """
    f = features
    scores = {k: 0 for k in EXERCISES}

    # ==================== 深蹲 ====================
    # 核心特征：站立、膝盖弯曲、躯干直立、脚距不大
    if f['knee_angle'] < 110:
        scores['squat'] += 45
    elif f['knee_angle'] < 130:
        scores['squat'] += 30
    elif f['knee_angle'] < 150:
        scores['squat'] += 10
    if not f['body_horizontal'] and not f['body_lying']:
        scores['squat'] += 15
    if f['hip_angle'] < 140:
        scores['squat'] += 10
    if f['torso_upright']:
        scores['squat'] += 10
    # 脚距正常（不是箭步蹲的大跨步）
    if f.get('ankle_dist', 0) < 120:
        scores['squat'] += 10
    # 负分：手臂深弯不是深蹲
    if f['elbows_deep_bent']:
        scores['squat'] -= 15
    # 负分：身体前倾太多是硬拉不是深蹲
    if f['body_forward'] > 40:
        scores['squat'] -= 20

    # ==================== 箭步蹲 ====================
    # 核心特征：膝盖弯曲、两腿角度差大、脚距大
    if f['knee_spread'] > 40 and f['knees_bent']:
        scores['lunge'] += 45
    elif f['knee_spread'] > 25 and f['knees_bent']:
        scores['lunge'] += 25
    if f['knee_angle'] < 130:
        scores['lunge'] += 15
    if not f['body_horizontal'] and not f['body_lying']:
        scores['lunge'] += 10
    # 脚踝间距大是箭步蹲的关键特征
    if f.get('ankle_dist', 0) > 100:
        scores['lunge'] += 15
    # 负分：脚距小不太可能是箭步蹲
    if f.get('ankle_dist', 0) < 60:
        scores['lunge'] -= 20

    # ==================== 俯卧撑 ====================
    # 核心特征：身体水平、手臂弯曲
    if f['body_horizontal'] and f['elbows_bent']:
        scores['pushup'] += 50
    elif f['body_horizontal']:
        scores['pushup'] += 25
    # 负分：站立状态不是俯卧撑
    if f['torso_upright'] and not f['body_horizontal']:
        scores['pushup'] -= 30
    # 负分：躺着不是俯卧撑
    if f['body_lying']:
        scores['pushup'] -= 15

    # ==================== 引体向上 ====================
    # 核心特征：肘部高于肩膀、手臂弯曲
    if f['elbow_above_shoulder'] and f['elbows_deep_bent']:
        scores['pullup'] += 50
    elif f['elbow_above_shoulder'] and f['elbows_bent']:
        scores['pullup'] += 35
    # 负分：肘部不在上方不是引体向上
    if not f['elbow_above_shoulder']:
        scores['pullup'] -= 25

    # ==================== 仰卧起坐 ====================
    # 核心特征：躺着、髋角小
    if f['body_lying'] and f['hip_angle'] < 110:
        scores['situp'] += 50
    elif f['body_lying'] and f['hip_angle'] < 140:
        scores['situp'] += 30
    elif f['body_lying']:
        scores['situp'] += 15
    # 负分：站立不是仰卧起坐
    if f['torso_upright']:
        scores['situp'] -= 30

    # ==================== 平板支撑 ====================
    # 核心特征：身体水平、手臂伸直、躯干平
    if f['body_horizontal'] and not f['elbows_bent'] and f['torso_tilt'] < 20:
        scores['plank'] += 50
    elif f['body_horizontal'] and not f['elbows_bent']:
        scores['plank'] += 30
    # 负分：手臂弯曲不是平板支撑（可能是俯卧撑）
    if f['body_horizontal'] and f['elbows_bent']:
        scores['plank'] -= 20
    # 负分：站立不是平板支撑
    if f['torso_upright'] and not f['body_horizontal']:
        scores['plank'] -= 30

    # ==================== 臀桥 ====================
    # 核心特征：躺着、髋角变化
    if f['body_lying'] and f['hip_angle'] < 120:
        scores['glute'] += 50
    elif f['body_lying'] and f['hip_angle'] < 150:
        scores['glute'] += 25
    # 负分：站立不是臀桥
    if f['torso_upright']:
        scores['glute'] -= 30

    # ==================== 开合跳 ====================
    # 核心特征：手距大、脚距大（用归一化比例判断）
    hr = f.get('hand_dist_ratio', 0)
    fr = f.get('foot_dist_ratio', 0)
    if hr > 1.5 and fr > 1.0:
        scores['jump'] += 55
    elif hr > 1.0 or fr > 0.8:
        scores['jump'] += 25
    # 负分：手臂弯曲不是开合跳
    if f['elbows_deep_bent']:
        scores['jump'] -= 20
    # 负分：身体不直立不是开合跳
    if not f['torso_upright']:
        scores['jump'] -= 15

    # ==================== 高抬腿 ====================
    # 核心特征：膝盖抬起高度大
    if f['knee_lift'] > 80:
        scores['knees'] += 50
    elif f['knee_lift'] > 50:
        scores['knees'] += 30
    # 负分：身体不直立不是高抬腿
    if not f['torso_upright']:
        scores['knees'] -= 20

    # ==================== 弯举 ====================
    # 核心特征：手臂弯曲、肘部在身体侧面、手腕低于肩膀、站立
    if f['elbows_deep_bent'] and f['elbow_at_side'] and not f['elbow_above_shoulder']:
        scores['curl'] += 35
    elif f['elbows_bent'] and f['elbow_at_side'] and not f['elbow_above_shoulder']:
        scores['curl'] += 20
    if not f['knees_bent']:
        scores['curl'] += 15
    # 手腕不在肩膀以上（弯举时手腕在胸前高度）
    if not f.get('wrist_above_shoulder', False):
        scores['curl'] += 10
    # 负分：膝盖弯曲不是弯举
    if f['knees_bent']:
        scores['curl'] -= 25
    # 负分：肘部高于肩膀不是弯举（可能是引体向上或推举）
    if f['elbow_above_shoulder']:
        scores['curl'] -= 20
    # 负分：身体不直立不是弯举
    if not f['torso_upright']:
        scores['curl'] -= 15

    # ==================== 侧平举 ====================
    # 核心特征：手距大、肘部在肩膀附近高度、手臂不太弯
    hr = f.get('hand_dist_ratio', 0)
    if hr > 1.2 and f['elbow_at_side'] and not f['elbows_deep_bent']:
        scores['raise'] += 35
    if f['elbow_above_shoulder'] and not f['elbows_deep_bent']:
        scores['raise'] += 20
    # 手腕高于肩膀
    if f.get('wrist_above_shoulder', False):
        scores['raise'] += 10
    # 负分：手臂深弯不是侧平举
    if f['elbows_deep_bent']:
        scores['raise'] -= 20

    # ==================== 推举 ====================
    # 核心特征：肘部高于肩膀、手臂伸直或微弯
    if f['elbow_above_shoulder'] and not f['elbows_bent']:
        scores['press'] += 40
    elif f['elbow_above_shoulder']:
        scores['press'] += 20
    # 手腕高于肩膀
    if f.get('wrist_above_shoulder', False):
        scores['press'] += 10
    # 负分：手臂弯曲太多不是推举
    if f['elbows_deep_bent'] and f['elbow_above_shoulder']:
        scores['press'] -= 15

    # ==================== 划船 ====================
    # 核心特征：手臂弯曲、肘部在身体侧面、身体微前倾
    if f['elbows_bent'] and f['elbow_at_side'] and not f['elbow_above_shoulder']:
        scores['row'] += 25
    if f['body_forward'] > 15 and f['elbows_bent']:
        scores['row'] += 15
    # 负分：身体直立不太可能是划船
    if f['torso_upright'] and not f['elbows_bent']:
        scores['row'] -= 15

    # ==================== 硬拉 ====================
    # 核心特征：身体前倾大、膝盖微弯、躯干不直立
    if f['body_forward'] > 45 and f['knee_angle'] > 120:
        scores['deadlift'] += 45
    elif f['body_forward'] > 30:
        scores['deadlift'] += 20
    # 负分：身体直立不是硬拉
    if f['torso_upright']:
        scores['deadlift'] -= 25
    # 负分：膝盖弯曲太多不是硬拉（可能是深蹲）
    if f['knee_angle'] < 110:
        scores['deadlift'] -= 15

    # ==================== 卧推 ====================
    # 核心特征：手臂弯曲、躺着或接近躺着
    if f['body_lying'] and f['elbows_bent']:
        scores['chest'] += 30
    elif f['elbows_bent'] and not f['knees_bent'] and not f['torso_upright']:
        scores['chest'] += 15
    # 负分：站立不是卧推
    if f['torso_upright']:
        scores['chest'] -= 20

    # ==================== 波比跳 ====================
    # 核心特征：身体水平 + 膝盖弯曲，或从撑地到站立的过渡
    if f['body_horizontal'] and f['knees_bent']:
        scores['burpee'] += 40
    if f['knee_angle'] < 100 and f['torso_tilt'] > 45:
        scores['burpee'] += 25

    # ==================== 判定 ====================
    best = max(scores, key=scores.get)
    # 阈值从 20 提高到 30，减少低置信度误识别
    return best if scores[best] >= 30 else None
