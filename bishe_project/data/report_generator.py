"""
训练报告生成器 — 生成 HTML 格式的训练报告
"""
import os
import time
from datetime import datetime

from bishe_project.config import EXERCISES


class ReportGenerator:
    def __init__(self, output_dir='reports'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_session_report(self, records, duration_seconds):
        """
        生成单次训练的 HTML 报告。
        records: [(exercise_name, count, form_score, timestamp), ...]
        duration_seconds: int
        返回: 报告文件路径
        """
        now = datetime.now()
        filename = f"report_{now.strftime('%Y%m%d_%H%M%S')}.html"
        filepath = os.path.join(self.output_dir, filename)

        total_reps = sum(r[1] for r in records)
        exercises_done = len(set(r[0] for r in records))
        avg_score = sum(r[2] for r in records) / len(records) if records else 0

        m, s = divmod(int(duration_seconds), 60)
        h, m = divmod(m, 60)
        duration_str = f"{h}:{m:02d}:{s:02d}" if h > 0 else f"{m}:{s:02d}"

        # 构建动作记录行
        rows_html = ""
        for name, count, score, ts in records:
            score_class = "good" if score >= 0.8 else ("fair" if score >= 0.6 else "poor")
            score_text = f"{score:.0%}"
            rows_html += f"""
            <tr>
                <td>{name}</td>
                <td>{count}</td>
                <td class="{score_class}">{score_text}</td>
                <td>{datetime.fromtimestamp(ts).strftime('%H:%M:%S')}</td>
            </tr>"""

        # 构建柱状图数据（SVG）
        max_count = max((r[1] for r in records), default=1)
        chart_bars = ""
        bar_width = 50
        gap = 10
        for i, (name, count, score, ts) in enumerate(records):
            bar_h = max(5, int(count / max(max_count, 1) * 150))
            color = "#4CAF50" if score >= 0.8 else ("#FFC107" if score >= 0.6 else "#F44336")
            x = i * (bar_width + gap) + 20
            chart_bars += f"""
            <rect x="{x}" y="{170 - bar_h}" width="{bar_width}" height="{bar_h}" fill="{color}" rx="3"/>
            <text x="{x + bar_width // 2}" y="188" text-anchor="middle" font-size="10" fill="#ccc">{name}</text>
            <text x="{x + bar_width // 2}" y="{165 - bar_h}" text-anchor="middle" font-size="11" fill="#fff">{count}</text>
            """

        chart_width = max(300, len(records) * (bar_width + gap) + 40)

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>训练报告 - {now.strftime('%Y-%m-%d %H:%M')}</title>
<style>
    body {{ font-family: 'Microsoft YaHei', sans-serif; background: #1a1a2e; color: #eee; margin: 0; padding: 20px; }}
    .container {{ max-width: 800px; margin: 0 auto; }}
    h1 {{ color: #4a9eff; text-align: center; margin-bottom: 30px; }}
    .summary {{ display: flex; justify-content: space-around; margin-bottom: 30px; }}
    .summary-item {{ text-align: center; padding: 15px 25px; background: #16213e; border-radius: 10px; }}
    .summary-item .value {{ font-size: 32px; font-weight: bold; color: #4a9eff; }}
    .summary-item .label {{ font-size: 14px; color: #888; margin-top: 5px; }}
    table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
    th {{ background: #16213e; padding: 12px; text-align: left; color: #4a9eff; }}
    td {{ padding: 10px 12px; border-bottom: 1px solid #333; }}
    tr:hover {{ background: #16213e; }}
    .good {{ color: #4CAF50; font-weight: bold; }}
    .fair {{ color: #FFC107; }}
    .poor {{ color: #F44336; }}
    .chart {{ background: #16213e; border-radius: 10px; padding: 20px; margin: 20px 0; text-align: center; }}
    .footer {{ text-align: center; color: #555; margin-top: 30px; font-size: 12px; }}
</style>
</head>
<body>
<div class="container">
    <h1>🏋️ AI 健身训练报告</h1>
    <p style="text-align:center; color:#888;">{now.strftime('%Y年%m月%d日 %H:%M')}</p>

    <div class="summary">
        <div class="summary-item">
            <div class="value">{duration_str}</div>
            <div class="label">训练时长</div>
        </div>
        <div class="summary-item">
            <div class="value">{exercises_done}</div>
            <div class="label">动作种类</div>
        </div>
        <div class="summary-item">
            <div class="value">{total_reps}</div>
            <div class="label">总次数</div>
        </div>
        <div class="summary-item">
            <div class="value">{avg_score:.0%}</div>
            <div class="label">平均评分</div>
        </div>
    </div>

    <div class="chart">
        <h3 style="color:#aaa;">动作次数分布</h3>
        <svg width="{chart_width}" height="200" style="display:block;margin:0 auto;">
            {chart_bars}
        </svg>
    </div>

    <h3 style="color:#aaa;">详细记录</h3>
    <table>
        <thead>
            <tr><th>动作</th><th>次数</th><th>评分</th><th>时间</th></tr>
        </thead>
        <tbody>
            {rows_html}
        </tbody>
    </table>

    <div class="footer">
        <p>由 AI 健身动作实时监测系统生成</p>
    </div>
</div>
</body>
</html>"""

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)

        return filepath
