"""
动作检测器 — 16 种动作的状态机 + 计数 + 姿势纠错
"""
from bishe_project.config import EXERCISES


class ExerciseChecker:
    def __init__(self):
        self.counts = {k: 0 for k in EXERCISES}
        self.state = "准备"
        self.prev_exercise = None
        self._form_score = 1.0  # 0~1 姿势评分

    @property
    def form_score(self):
        return self._form_score

    def reset(self):
        self.state = "准备"
        self._form_score = 1.0

    def process(self, exercise_key, features, voice=None, timestamp=None):
        """
        根据识别出的动作和特征，更新状态、计数、纠错信息。
        返回: [(text, color), ...] 用于界面显示
        """
        if exercise_key and exercise_key != self.prev_exercise:
            self.reset()
            self.prev_exercise = exercise_key

        if not exercise_key or exercise_key not in self.CHECKERS:
            return []

        lines = self.CHECKERS[exercise_key](self, features, voice, timestamp)
        return lines

    # ==================== 深蹲 ====================
    def check_squat(self, f, voice, ts):
        ag = f['knee_angle']
        if ag > 160:
            if self.state == "下蹲":
                self.counts['squat'] += 1
            self.state = "站立"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 100 <= ag <= 130:
            self.state = "标准"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif ag < 100:
            self.state = "过深"
            c = (0, 0, 255)
            self._form_score = 0.3
            if voice and ts:
                voice.say("蹲太深了", ts)
        else:
            self.state = "过浅"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("再蹲低一点", ts)
        return [
            ("膝盖: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['squat']), (255, 255, 0)),
        ]

    # ==================== 箭步蹲 ====================
    def check_lunge(self, f, voice, ts):
        ag = f['knee_angle']
        if ag > 160:
            if self.state == "下蹲":
                self.counts['lunge'] += 1
            self.state = "站立"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 80 <= ag <= 110:
            self.state = "标准箭步"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif ag < 80:
            self.state = "膝盖过低"
            c = (0, 0, 255)
            self._form_score = 0.3
            if voice and ts:
                voice.say("膝盖不要触地", ts)
        else:
            self.state = "蹲不够"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("再蹲下去", ts)
        return [
            ("前膝: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['lunge']), (255, 255, 0)),
        ]

    # ==================== 俯卧撑 ====================
    def check_pushup(self, f, voice, ts):
        ag = f['elbow_angle']
        if ag > 160:
            if self.state == "弯曲":
                self.counts['pushup'] += 1
            self.state = "撑起"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 70 <= ag <= 110:
            self.state = "标准"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif ag < 70:
            self.state = "过深"
            c = (0, 0, 255)
            self._form_score = 0.3
            if voice and ts:
                voice.say("弯曲过度", ts)
        else:
            self.state = "不够低"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("再往下压", ts)
        return [
            ("手肘: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['pushup']), (255, 255, 0)),
        ]

    # ==================== 引体向上 ====================
    def check_pullup(self, f, voice, ts):
        ag = f['elbow_angle']
        if ag > 160:
            if self.state == "拉起":
                self.counts['pullup'] += 1
            self.state = "悬垂"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 60 <= ag <= 100:
            self.state = "标准拉起"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif ag < 60:
            self.state = "拉过头"
            c = (0, 0, 255)
            self._form_score = 0.4
        else:
            self.state = "没拉到位"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("再拉高一点", ts)
        return [
            ("手肘: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['pullup']), (255, 255, 0)),
        ]

    # ==================== 仰卧起坐 ====================
    def check_situp(self, f, voice, ts):
        ag = f['hip_angle']
        if ag > 160:
            if self.state == "起身":
                self.counts['situp'] += 1
            self.state = "躺下"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 90 <= ag <= 130:
            self.state = "标准起身"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif ag < 90:
            self.state = "起太高"
            c = (0, 0, 255)
            self._form_score = 0.4
            if voice and ts:
                voice.say("起身过高", ts)
        else:
            self.state = "没起来"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("再起来一点", ts)
        return [
            ("身体: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['situp']), (255, 255, 0)),
        ]

    # ==================== 平板支撑 ====================
    def check_plank(self, f, voice, ts):
        tilt = f['torso_tilt']
        if 0 <= tilt <= 15:
            self.state = "标准平板"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif tilt > 25:
            self.state = "塌腰"
            c = (0, 0, 255)
            self._form_score = 0.3
            if voice and ts:
                voice.say("臀部抬高", ts)
        else:
            self.state = "臀部太高"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("臀部放低", ts)
        return [
            ("身体: %d度" % int(tilt), (255, 255, 255)),
            ("状态: " + self.state, c),
        ]

    # ==================== 臀桥 ====================
    def check_glute(self, f, voice, ts):
        ag = f['hip_angle']
        if ag > 160:
            if self.state == "抬起":
                self.counts['glute'] += 1
            self.state = "放下"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 120 <= ag <= 150:
            self.state = "标准臀桥"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif ag < 120:
            self.state = "抬太高"
            c = (0, 0, 255)
            self._form_score = 0.4
        else:
            self.state = "没抬起"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("臀部再抬高", ts)
        return [
            ("髋角: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['glute']), (255, 255, 0)),
        ]

    # ==================== 开合跳 ====================
    def check_jump(self, f, voice, ts):
        hd, fd = f['hand_dist'], f['foot_dist']
        if hd > 200 and fd > 150:
            if self.state == "并脚":
                self.counts['jump'] += 1
            self.state = "展开"
            c = (255, 0, 0)
            self._form_score = 0.9
        else:
            self.state = "并脚"
            c = (0, 255, 0)
            self._form_score = 1.0
        if fd > 150 and hd < 200:
            if voice and ts:
                voice.say("手臂再打开", ts)
            self._form_score = 0.5
        return [
            ("手距: %d" % int(hd), (255, 255, 255)),
            ("脚距: %d" % int(fd), (200, 200, 200)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['jump']), (255, 255, 0)),
        ]

    # ==================== 高抬腿 ====================
    def check_knees(self, f, voice, ts):
        kh = f['knee_lift']
        if kh > 60:
            if self.state == "低":
                self.counts['knees'] += 1
            self.state = "高"
            c = (255, 0, 0)
            self._form_score = 0.9
        else:
            self.state = "低"
            c = (0, 255, 0)
            self._form_score = 1.0
        if kh < 30:
            if voice and ts:
                voice.say("膝盖再抬高", ts)
            self._form_score = 0.4
        return [
            ("膝高: %dpx" % int(kh), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['knees']), (255, 255, 0)),
        ]

    # ==================== 弯举 ====================
    def check_curl(self, f, voice, ts):
        ag = f['elbow_angle']
        if ag > 160:
            if self.state == "弯曲":
                self.counts['curl'] += 1
            self.state = "伸直"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 50 <= ag <= 100:
            self.state = "标准弯曲"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif ag < 50:
            self.state = "过度"
            c = (0, 0, 255)
            self._form_score = 0.3
        else:
            self.state = "不够"
            c = (0, 0, 255)
            self._form_score = 0.5
            if voice and ts:
                voice.say("再弯一点", ts)
        return [
            ("手肘: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['curl']), (255, 255, 0)),
        ]

    # ==================== 侧平举 ====================
    def check_raise(self, f, voice, ts):
        hd = f['hand_dist']
        if hd < 80:
            if self.state == "抬起":
                self.counts['raise'] += 1
            self.state = "放下"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif hd > 180:
            self.state = "标准高度"
            c = (255, 0, 0)
            self._form_score = 0.9
        else:
            self.state = "过渡"
            c = (200, 200, 0)
            self._form_score = 0.7
        return [
            ("手距: %d" % int(hd), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['raise']), (255, 255, 0)),
        ]

    # ==================== 推举 ====================
    def check_press(self, f, voice, ts):
        ag = f['elbow_angle']
        if ag > 160:
            if self.state == "弯曲":
                self.counts['press'] += 1
            self.state = "推起"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 70 <= ag <= 110:
            self.state = "标准下放"
            c = (255, 0, 0)
            self._form_score = 0.9
        else:
            self.state = "过渡"
            c = (200, 200, 0)
            self._form_score = 0.7
        return [
            ("手肘: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['press']), (255, 255, 0)),
        ]

    # ==================== 划船 ====================
    def check_row(self, f, voice, ts):
        ag = f['elbow_angle']
        if ag > 150:
            if self.state == "后拉":
                self.counts['row'] += 1
            self.state = "前伸"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 70 <= ag <= 110:
            self.state = "标准后拉"
            c = (255, 0, 0)
            self._form_score = 0.9
        else:
            self.state = "过渡"
            c = (200, 200, 0)
            self._form_score = 0.7
        return [
            ("手肘: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['row']), (255, 255, 0)),
        ]

    # ==================== 硬拉 ====================
    def check_deadlift(self, f, voice, ts):
        tilt = f['body_forward']
        if tilt < 20:
            if self.state == "弯腰":
                self.counts['deadlift'] += 1
            self.state = "站直"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 30 <= tilt <= 60:
            self.state = "标准硬拉"
            c = (255, 0, 0)
            self._form_score = 0.9
        elif tilt > 70:
            self.state = "弯太深"
            c = (0, 0, 255)
            self._form_score = 0.3
            if voice and ts:
                voice.say("背部挺直", ts)
        else:
            self.state = "过渡"
            c = (200, 200, 0)
            self._form_score = 0.7
        return [
            ("前倾: %d度" % int(tilt), (255, 255, 255)),
            ("髋角: %d度" % int(f['hip_angle']), (200, 200, 200)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['deadlift']), (255, 255, 0)),
        ]

    # ==================== 卧推 ====================
    def check_chest(self, f, voice, ts):
        ag = f['elbow_angle']
        if ag > 160:
            if self.state == "弯曲":
                self.counts['chest'] += 1
            self.state = "推起"
            c = (0, 255, 0)
            self._form_score = 1.0
        elif 70 <= ag <= 110:
            self.state = "标准下放"
            c = (255, 0, 0)
            self._form_score = 0.9
        else:
            self.state = "过渡"
            c = (200, 200, 0)
            self._form_score = 0.7
        return [
            ("手肘: %d度" % int(ag), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['chest']), (255, 255, 0)),
        ]

    # ==================== 波比跳 ====================
    def check_burpee(self, f, voice, ts):
        if f['body_horizontal']:
            self.state = "撑地"
            c = (255, 0, 0)
            self._form_score = 0.8
        elif f['knee_angle'] < 110:
            self.state = "下蹲"
            c = (200, 200, 0)
            self._form_score = 0.7
        else:
            if self.state == "撑地":
                self.counts['burpee'] += 1
            self.state = "站立"
            c = (0, 255, 0)
            self._form_score = 1.0
        return [
            ("膝盖: %d度" % int(f['knee_angle']), (255, 255, 255)),
            ("状态: " + self.state, c),
            ("计数: " + str(self.counts['burpee']), (255, 255, 0)),
        ]

    # ==================== 检查器映射 ====================
    CHECKERS = {
        'squat': check_squat,
        'lunge': check_lunge,
        'pushup': check_pushup,
        'pullup': check_pullup,
        'situp': check_situp,
        'plank': check_plank,
        'glute': check_glute,
        'jump': check_jump,
        'knees': check_knees,
        'curl': check_curl,
        'raise': check_raise,
        'press': check_press,
        'row': check_row,
        'deadlift': check_deadlift,
        'chest': check_chest,
        'burpee': check_burpee,
    }

    def get_total_reps(self):
        """获取所有动作的总次数"""
        return sum(self.counts.values())

    def get_exercise_summary(self):
        """获取有计数的动作摘要"""
        return {EXERCISES[k]: v for k, v in self.counts.items() if v > 0}
