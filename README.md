# AI 健身动作实时监测系统

基于 YOLOv8 姿态估计的健身动作实时识别与纠正系统，支持摄像头实时检测、动作识别、错误提示和语音反馈。

## 功能特点

- 🎯 **实时姿态检测**：基于 YOLOv8-Pose 模型，实时检测人体 17 个关键点
- 🏋️ **多动作识别**：支持 16 种常见健身动作（深蹲、俯卧撑、引体向上等）
- ✅ **动作质量评估**：自动检测动作是否标准，提供纠正建议
- 🗣️ **语音反馈**：实时语音播报动作状态和错误提示
- 🖥️ **图形界面**：美观的 PyQt5 暗色主题界面
- 📊 **数据统计**：记录运动次数、时长、卡路里消耗等

## 支持的健身动作

| 动作 | 英文名 | 动作 | 英文名 |
|------|--------|------|--------|
| 深蹲 | squat | 俯卧撑 | pushup |
| 箭步蹲 | lunge | 引体向上 | pullup |
| 仰卧起坐 | situp | 平板支撑 | plank |
| 臀桥 | glute | 开合跳 | jump |
| 高抬腿 | knees | 弯举 | curl |
| 侧平举 | raise | 推举 | press |
| 划船 | row | 硬拉 | deadlift |
| 卧推 | chest | 波比跳 | burpee |

## 环境要求

- **操作系统**：Windows 10/11
- **Python**：3.8 或更高版本
- **摄像头**：内置或外接 USB 摄像头
- **GPU**（可选）：NVIDIA GPU 支持 CUDA 可加速推理

## 安装步骤

### 1. 克隆或下载项目

```bash
# 将项目文件夹放到本地目录
```

### 2. 安装 Python 依赖

```bash
# 进入项目目录
cd bishe_project

# 安装依赖
pip install -r requirements.txt
```

### 3. 下载模型文件

确保 `yolov8n-pose.pt` 模型文件位于项目根目录（与 `bishe_project` 文件夹同级）。

## 使用方法

### 图形界面模式（推荐）

```bash
# 使用默认摄像头启动
python bishe_project/main.py

# 指定摄像头编号
python bishe_project/main.py --camera 1

# 指定模型路径
python bishe_project/main.py --model yolov8n-pose.pt
```

### 控制台模式

```bash
# 不启动图形界面，直接在控制台显示
python bishe_project/main.py --no-gui
```

### 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--camera` | 摄像头编号 | 0 |
| `--model` | 模型文件路径 | yolov8n-pose.pt |
| `--no-gui` | 使用控制台模式 | 否 |

## 项目结构

```
yolo/
├── yolov8n-pose.pt              # YOLOv8 姿态估计模型
├── requirements.txt             # 依赖包列表
├── README.md                    # 项目说明文档
│
└── bishe_project/               # 项目源代码
    ├── main.py                  # 主入口
    ├── config.py                # 全局配置
    │
    ├── core/                    # 核心算法模块
    │   ├── pose_estimator.py    # 姿态估计器
    │   ├── feature_extractor.py # 特征提取
    │   ├── exercise_identifier.py # 动作识别
    │   └── exercise_checker.py  # 动作质量检查
    │
    ├── detection/               # 检测模块
    │   ├── person_tracker.py    # 人员跟踪
    │   ├── temporal_smoother.py # 时序平滑
    │   └── transition_detector.py # 动作转换检测
    │
    ├── gui/                     # 图形界面模块
    │   ├── main_window.py       # 主窗口
    │   ├── video_widget.py      # 视频显示组件
    │   ├── stats_panel.py       # 统计面板
    │   └── history_panel.py     # 历史记录面板
    │
    ├── utils/                   # 工具模块
    │   ├── voice_feedback.py    # 语音反馈
    │   ├── text_renderer.py     # 文字渲染
    │   ├── skeleton_drawer.py   # 骨架绘制
    │   └── performance_monitor.py # 性能监控
    │
    └── data/                    # 数据模块
        ├── workout_record.py    # 运动记录
        ├── session_manager.py   # 会话管理
        └── report_generator.py  # 报告生成
```

## 使用说明

1. **启动程序**：运行 `python bishe_project/main.py`
2. **站在摄像头前**：确保全身在画面中
3. **开始运动**：系统会自动识别动作类型
4. **查看反馈**：
   - 界面显示动作名称、计数、角度等信息
   - 语音播报动作状态和错误提示
5. **退出程序**：点击关闭按钮或按 `Ctrl+C`

## 常见问题

### Q: 摄像头无法打开？
A: 检查摄像头是否被其他程序占用，或尝试指定其他摄像头编号 `--camera 1`

### Q: 检测不准确？
A: 确保光线充足，全身在画面中，避免遮挡

### Q: 没有语音反馈？
A: 语音功能仅支持 Windows 系统，需要安装 `comtypes` 库

### Q: 运行缓慢？
A: 如果有 NVIDIA GPU，安装 CUDA 版本的 PyTorch 可显著加速

## 技术栈

- **深度学习**：YOLOv8 (Ultralytics)
- **计算机视觉**：OpenCV
- **图形界面**：PyQt5
- **语音合成**：Windows SAPI
- **编程语言**：Python 3.8+

## 许可证

本项目仅用于学术研究和学习目的。

## 作者

毕业设计项目

---

如有问题或建议，欢迎反馈！
# Real-Time-Fitness-Motion-Monitoring-System
# Real-Time-Fitness-Motion-Monitoring-System
