#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《门卫视》项目详细讲解 PDF（面向小白）。"""

from pathlib import Path

from fpdf import FPDF

OUT_DIR = Path(r"e:\xulian\vscode\RK3566_Project\docs")
OUT_PDF = OUT_DIR / "门卫视_项目详细讲解.pdf"

# Windows 常见中文字体
FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\msyh.ttc"),
    Path(r"C:\Windows\Fonts\msyhbd.ttc"),
    Path(r"C:\Windows\Fonts\simhei.ttf"),
    Path(r"C:\Windows\Fonts\simsun.ttc"),
]


class GuidePDF(FPDF):
    def __init__(self, font_path: Path):
        super().__init__(format="A4", unit="mm")
        self.font_path = str(font_path)
        # 同一份中文字体用于常规/加粗（避免 TTC 双 style 异常）
        self.add_font("CN", fname=self.font_path)
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(16, 16, 16)

    def _write(self, text: str, size: float = 11, line_h: float = 6.5, align: str = "L"):
        self.set_x(self.l_margin)
        self.set_font("CN", size=size)
        self.multi_cell(self.epw, line_h, text, align=align)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_text_color(120, 120, 120)
        self._write("门卫视 · RK3566 智能值守终端 · 项目详细讲解", size=9, line_h=6)
        self.set_draw_color(200, 200, 200)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-14)
        self.set_text_color(140, 140, 140)
        self.set_x(self.l_margin)
        self.set_font("CN", size=9)
        self.cell(self.epw, 8, f"第 {self.page_no()} 页", align="C")

    def h1(self, text: str):
        self.set_text_color(10, 80, 140)
        self._write(text, size=18, line_h=10)
        self.ln(2)
        self.set_text_color(0, 0, 0)

    def h2(self, text: str):
        self.ln(2)
        self.set_text_color(20, 100, 90)
        self._write(text, size=14, line_h=8)
        self.ln(1)
        self.set_text_color(0, 0, 0)

    def h3(self, text: str):
        self.ln(1)
        self.set_text_color(60, 60, 60)
        self._write(text, size=12, line_h=7)
        self.set_text_color(0, 0, 0)

    def p(self, text: str):
        self._write(text, size=11, line_h=6.5)
        self.ln(1.5)

    def bullet(self, text: str):
        self._write(f"• {text}", size=11, line_h=6.5)
        self.ln(0.5)

    def code(self, text: str):
        self.set_fill_color(245, 245, 245)
        self.set_x(self.l_margin)
        self.set_font("CN", size=9.5)
        self.multi_cell(self.epw, 5.5, text, fill=True)
        self.ln(2)

    def tip(self, text: str):
        self.set_fill_color(232, 245, 253)
        self.set_x(self.l_margin)
        self.set_font("CN", size=10.5)
        self.multi_cell(self.epw, 6, f"【小白提示】{text}", fill=True)
        self.ln(2)


def pick_font() -> Path:
    for p in FONT_CANDIDATES:
        if p.exists():
            return p
    raise SystemExit("未找到中文字体，请安装微软雅黑或黑体。")


def build():
    font = pick_font()
    pdf = GuidePDF(font)
    pdf.add_page()

    # ===== 封面 =====
    pdf.ln(30)
    pdf.set_text_color(10, 80, 140)
    pdf._write("门卫视", size=26, line_h=14, align="C")
    pdf.set_text_color(40, 40, 40)
    pdf._write("RK3566 智能值守终端", size=16, line_h=10, align="C")
    pdf.ln(6)
    pdf._write("项目详细讲解文档（小白可读版）", size=13, line_h=8, align="C")
    pdf.ln(10)
    pdf.set_text_color(80, 80, 80)
    pdf._write(
        "内容覆盖：整体架构、V4L2 摄像头采集、帧差值守、"
        "RKNN/NPU 行人检测、MQTT 通信、协议、存储、界面与运行部署。",
        size=11,
        line_h=7,
        align="C",
    )
    pdf.ln(16)
    pdf._write("对应工程：rk3566_hub", size=11, line_h=7, align="C")
    pdf._write("面向读者：想看懂项目原理的同学 / 面试前复习", size=11, line_h=7, align="C")

    # ===== 目录页 =====
    pdf.add_page()
    pdf.h1("目录")
    for line in [
        "1. 项目是做什么的（一分钟看懂）",
        "2. 整体架构与数据流",
        "3. 源码目录怎么对应模块",
        "4. 核心模块详解：V4L2 摄像头采集",
        "5. 核心模块详解：帧差值守（Presence）",
        "6. 核心模块详解：RKNN / NPU 行人检测",
        "7. 核心模块详解：MQTT 与消息协议",
        "8. 存储模块：SQLite",
        "9. 界面模块：Qt 主窗口",
        "10. 编译、模型转换与板端运行",
        "11. 常见问题排查",
        "12. 面试可以怎么讲",
    ]:
        pdf.p(line)

    # ===== 1 =====
    pdf.add_page()
    pdf.h1("1. 项目是做什么的（一分钟看懂）")
    pdf.p(
        "「门卫视」是跑在瑞芯微 RK3566 开发板上的智能门口值守终端。"
        "它用摄像头看着门口：有人靠近时本地可以亮屏提醒，并能把事件通过云平台发到手机。"
    )
    pdf.h3("你可以把它理解成三句话")
    pdf.bullet("眼睛：摄像头把画面采进来（V4L2）")
    pdf.bullet("大脑：判断「画面动了没有」以及「是不是人」（帧差 + NPU）")
    pdf.bullet("嘴巴：把结果告诉手机/云端（MQTT）")
    pdf.h3("当前已经实现的能力")
    pdf.bullet("摄像头实时预览（NV12 采集，转 RGB 显示）")
    pdf.bullet("帧差值守：有人活动亮屏，长时间无人可息屏")
    pdf.bullet("NPU 行人检测：YOLOv8n 转成 .rknn，板端实时推理并画框")
    pdf.bullet("MQTT：连接巴法云，订阅指令主题、发布事件主题")
    pdf.bullet("本地 SQLite 记录事件；Qt 界面展示状态与关闭按钮")
    pdf.tip(
        "帧差回答「有没有变化」，NPU 回答「像不像人」。"
        "两套现在是并行工作的：值守亮屏主要还靠帧差，NPU 额外给出更可信的 person_detected。"
    )

    # ===== 2 =====
    pdf.h1("2. 整体架构与数据流")
    pdf.h2("2.1 分层结构")
    pdf.p("从下到上可以分成四层：")
    pdf.bullet("硬件层：摄像头模组、RK3566（含 NPU）、屏幕、网络")
    pdf.bullet("系统层：Linux、V4L2 驱动节点 /dev/video*、librknnrt、libmosquitto")
    pdf.bullet("核心业务层（多为 C）：hub_v4l2、hub_presence、rknn_engine、hub_mqtt、hub_protocol、hub_db")
    pdf.bullet("应用层（Qt/C++）：CameraWorker、Detector、MqttClient、MainWindow")
    pdf.h2("2.2 一帧画面走完会发生什么")
    pdf.code(
        "摄像头传感器\n"
        "  → Linux V4L2 驱动写入环形缓冲\n"
        "  → hub_v4l2_read_rgb：DQBUF 取帧，NV12→RGB\n"
        "  → CameraWorker 发 frameReady 信号\n"
        "      ├→ MainWindow：显示预览（可画检测框）\n"
        "      ├→ PresenceGuard：帧差判断靠近/离开\n"
        "      └→ Detector：跳帧送入 RKNN，检出 person 则上报\n"
        "  → 事件可写入 SQLite，并可经 MQTT 发到手机"
    )
    pdf.h2("2.3 为什么要用「C 核心 + Qt 薄封装」")
    pdf.p(
        "摄像头、MQTT、数据库这些逻辑用 C 写，接口稳定、方便在板端调试；"
        "界面用 Qt，负责显示和按钮。网络回调在 mosquitto 线程里触发，"
        "Qt 封装会用 QueuedConnection 切回界面线程，避免在错误线程改控件导致崩溃。"
    )

    # ===== 3 =====
    pdf.add_page()
    pdf.h1("3. 源码目录怎么对应模块")
    pdf.code(
        "rk3566_hub/\n"
        "  src/main.cpp              程序入口，创建主窗口\n"
        "  src/ui/main_window.*      界面：预览、状态、按钮、联动\n"
        "  src/vision/\n"
        "    hub_v4l2_capture.*      V4L2 采集（核心）\n"
        "    camera_worker.*         Qt 线程里循环取帧\n"
        "    hub_presence.*          帧差占用检测（C）\n"
        "    presence_guard.*        Qt 封装值守\n"
        "    rknn_engine.*           RKNN 推理 + YOLO 后处理（核心）\n"
        "    detector.*              NPU 检测线程\n"
        "  src/net/\n"
        "    hub_mqtt.*              mosquitto 封装（核心）\n"
        "    mqtt_client.*           Qt 信号槽封装\n"
        "    hub_protocol.*          JSON 信封 build/parse\n"
        "    protocol.*              Qt/QJson 桥接\n"
        "  src/storage/\n"
        "    hub_db.* / database.*   SQLite\n"
        "  models/yolov8n.rknn       NPU 模型文件\n"
        "  scripts/run.sh            加载环境变量并启动\n"
        "  CMakeLists.txt            编译；HUB_HAVE_RKNN=1 才链 NPU"
    )

    # ===== 4 V4L2 =====
    pdf.add_page()
    pdf.h1("4. 核心模块详解：V4L2 摄像头采集")
    pdf.h2("4.1 先用生活比喻")
    pdf.p(
        "把摄像头想成一台不断吐照片的机器。Linux 不会让你直接摸传感器，"
        "而是给你一个设备文件，例如 /dev/video-camera0。"
        "V4L2（Video for Linux 2）就是「怎么跟这个设备文件说话」的一套标准接口："
        "用 open 打开，用 ioctl 下命令，用 mmap 映射内存，避免每帧都大量拷贝。"
    )
    pdf.h2("4.2 为什么是 NV12，不是直接 RGB")
    pdf.bullet("摄像头/ISP 输出常常是 YUV 系列，NV12 属于 YUV420")
    pdf.bullet("同样分辨率，NV12 大约只要 RGB 一半左右的数据量，省带宽、省内存")
    pdf.bullet("显示到 Qt 界面通常要 RGB，所以采集后再做 NV12→RGB 转换")
    pdf.p(
        "NV12 布局可以记成：先整幅亮度 Y（宽×高），再半高的 UV 交错存放。"
        "NV21 与它类似，只是 U/V 顺序相反。本项目默认 NV12，可用环境变量切 NV21。"
    )
    pdf.h2("4.3 环形缓冲：QBUF / DQBUF")
    pdf.p("这是面试高频点，务必搞懂：")
    pdf.bullet("先向驱动申请若干块缓冲（本项目大约 3 块），mmap 到用户态")
    pdf.bullet("QBUF：把空缓冲「交还给驱动」，让驱动去往里面写下一帧")
    pdf.bullet("DQBUF：从驱动「取出」已经写满的一帧，给你读像素")
    pdf.bullet("用完必须再 QBUF，否则空槽耗尽，后面取帧会卡住或失败")
    pdf.code(
        "开流前：QBUF 全部空槽 → STREAMON\n"
        "运行中：select 等待有数据 → DQBUF → 处理像素 → QBUF 归还\n"
        "结束：STREAMOFF → munmap → close"
    )
    pdf.h2("4.4 本项目 open 时做了什么（对照 hub_v4l2_capture.c）")
    pdf.bullet("open(设备, O_RDWR|O_NONBLOCK)：非阻塞，配合 select 超时")
    pdf.bullet("VIDIOC_QUERYCAP：看是否支持采集；瑞芯微优先走 MPLANE（多平面）")
    pdf.bullet("VIDIOC_S_FMT：协商分辨率与 NV12；以驱动返回的真实宽高、stride 为准")
    pdf.bullet("REQBUFS + QUERYBUF + mmap：建立环形缓冲")
    pdf.bullet("queue_all + STREAMON：开始出流")
    pdf.h3("什么是 stride？")
    pdf.p(
        "一行图像在内存里占用的字节数，可能因为对齐而大于「宽度」。"
        "如果假装 stride==width 去解，就会花屏。本项目用 pack_nv12 按行拷贝有效宽度，"
        "得到紧凑 NV12 再转 RGB。"
    )
    pdf.h2("4.5 CameraWorker 的角色")
    pdf.p(
        "C 库负责「取出一帧 RGB」；CameraWorker 放在独立 QThread 里循环调用，"
        "通过信号 frameReady 把 QImage 发给界面、值守和 NPU。"
        "这样采集不会卡住 UI 线程。"
    )
    pdf.tip(
        "排查摄像头：看 /dev/video* 是否存在；dmesg；v4l2-ctl --list-formats-ext；"
        "确认 S_FMT 是否成功；花屏先查 stride / NV12 与 NV21 是否搞反。"
    )

    # ===== 5 Presence =====
    pdf.add_page()
    pdf.h1("5. 核心模块详解：帧差值守（Presence）")
    pdf.h2("5.1 它在解决什么问题")
    pdf.p(
        "不需要识别「是谁」，只要知道「门口是不是刚有东西动了」。"
        "实现很轻：把当前帧和上一帧比较，变化足够大且持续若干次，就认为有人靠近；"
        "长时间几乎不动，就认为离开，可以息屏省电。"
    )
    pdf.h2("5.2 算法直觉")
    pdf.bullet("先把图缩到较小预览尺寸，降低计算量")
    pdf.bullet("逐像素看 RGB 差是否超过阈值")
    pdf.bullet("运动像素占比超过 motion_ratio，记一次命中")
    pdf.bullet("连续 confirm_hits 次命中 → near（靠近）")
    pdf.bullet("idle_ms 内几乎无运动 → away（离开）")
    pdf.h2("5.3 和 NPU 的关系")
    pdf.p(
        "帧差便宜、快，但灯光闪烁、宠物、窗帘也可能触发。"
        "NPU 更贵一点，但能回答「是不是人」。"
        "产品上更理想的策略是：帧差粗筛 + NPU 确认后再强告警；"
        "当前工程里两者并行，亮屏息屏仍主要由值守模块驱动。"
    )

    # ===== 6 RKNN =====
    pdf.add_page()
    pdf.h1("6. 核心模块详解：RKNN / NPU 行人检测")
    pdf.h2("6.1 小白版：NPU、模型、RKNN 分别是什么")
    pdf.bullet(
        "NPU：芯片上的「神经网络加速器」，专门跑深度学习推理，比纯 CPU 更省电更快"
    )
    pdf.bullet(
        "模型：像一本「已经训练好的说明书」。本项目用 YOLOv8n，擅长在图里找物体框"
    )
    pdf.bullet(
        "RKNN：瑞芯微的模型格式与运行时。PC 上把 ONNX 转成 .rknn；"
        "板子上用 librknnrt.so 加载并推理"
    )
    pdf.p(
        "记住这条生产线："
        "PyTorch/Ultralytics 权重 → 导出 ONNX →（PC）rknn-toolkit2 转 yolov8n.rknn →"
        "（板）rknn_init 加载 → 每帧 rknn_run → 后处理得到方框。"
    )
    pdf.h2("6.2 本项目推理链路（rknn_engine + Detector）")
    pdf.bullet("MainWindow 找到 models/yolov8n.rknn 或环境变量 HUB_RKNN_MODEL")
    pdf.bullet("Detector 在独立线程加载模型，避免卡住界面")
    pdf.bullet("收到摄像头帧后可跳帧（例如每 2 帧推 1 次），降低负载")
    pdf.bullet("rknn_engine_detect：letterbox 缩放到模型输入（如 640×640）→ NPU 推理")
    pdf.bullet("后处理解析 YOLO 输出（约 1×84×8400），做置信度过滤与 NMS")
    pdf.bullet("class_id==0 视为 person；超过阈值且过冷却时间，发 personDetected")
    pdf.bullet("界面把框画在预览上；并可 MQTT 上报 person_detected")
    pdf.h2("6.3 编译开关为什么重要")
    pdf.p(
        "CMake 里 HUB_HAVE_RKNN=1 时才会真正调用 librknnrt；"
        "若找不到 librknnrt.so，会编成 stub：程序能运行，但初始化 NPU 会失败。"
        "板端可用 ldd build/bin/rk3566_hub | grep rknn 确认是否链接成功。"
    )
    pdf.h2("6.4 模型转换时你踩过的坑（很有复盘价值）")
    pdf.bullet("虚拟机共享盘不能直接建 Python venv（符号链接不支持）→ venv 放家目录")
    pdf.bullet("GitHub 下 yolov8n.pt 超时 → Windows 下载后拷进工程")
    pdf.bullet("setuptools 过新会去掉 pkg_resources → 需降级")
    pdf.bullet("onnx 过新没有 onnx.mapping → 与 toolkit 2.3.2 不匹配，需降 onnx")
    pdf.bullet("toolkit 版本要与板端 librknnrt 对齐（你当前为 2.3.2）")
    pdf.tip(
        "简历/面试不要夸大成「自己训练了大模型」。更准确的说法是："
        "完成了 YOLOv8n 到 RKNN 的转换、板端部署，以及检测结果与业务事件的联动。"
    )

    # ===== 7 MQTT =====
    pdf.add_page()
    pdf.h1("7. 核心模块详解：MQTT 与消息协议")
    pdf.h2("7.1 MQTT 是什么（快递站比喻）")
    pdf.p(
        "MQTT 是一种轻量「发布/订阅」消息协议，特别适合物联网。"
        "设备不必互相直连，而是都连到 Broker（消息服务器）。"
        "你订阅某个主题，别人往这个主题发消息，你就能收到。"
    )
    pdf.h3("本项目巴法云约定")
    pdf.bullet("Broker：mqtt.bemfa.com:9501")
    pdf.bullet("认证方式一：ClientId = 用户私钥 UID（用户名密码可空）")
    pdf.bullet("rk3566cmd：手机 → 板子（板子订阅，收控屏等指令）")
    pdf.bullet("rk3566event：板子 → 手机（板子发布，上报值守/检测事件）")
    pdf.h2("7.2 hub_mqtt 模块职责")
    pdf.bullet("封装 libmosquitto：创建、连接、订阅、发布、重连相关逻辑")
    pdf.bullet("连接成功后订阅 cmd 主题")
    pdf.bullet("回调发生在 mosquitto 网络线程")
    pdf.bullet("Qt 的 MqttClient 把回调切到 UI 线程再发信号")
    pdf.h2("7.3 消息长什么样（hub_protocol）")
    pdf.p("三端统一的 JSON 信封，方便扩展：")
    pdf.code(
        '{\n'
        '  "type": "event 或 ack 或 cmd",\n'
        '  "id": "a1b2c3d4",\n'
        '  "ts": 1730000000,\n'
        '  "payload": {\n'
        '    "action": "person_near / person_detected / screen_on ...",\n'
        '    "其他业务字段": "..."\n'
        "  }\n"
        "}"
    )
    pdf.p(
        "UI 侧常用 QJsonObject 拼 payload，再经 protocol.cpp 转给 C 的 hub_protocol_build；"
        "收到 MQTT 字节流后再 parse 回 QJsonObject。频率不高，这点转换开销可接受。"
    )
    pdf.h2("7.4 典型业务事件")
    pdf.bullet("person_near / person_away：帧差值守")
    pdf.bullet("person_detected：NPU 确认有人（带 conf）")
    pdf.bullet("手机下发 screen_on / screen_off 等：板子订阅后执行")
    pdf.tip(
        "MQTT 负责「送到」，协议负责「双方都看得懂」。"
        "面试可以强调：主题划分清楚（cmd/event），payload 有 action，便于手机与板端解耦。"
    )

    # ===== 8 Storage =====
    pdf.add_page()
    pdf.h1("8. 存储模块：SQLite")
    pdf.p(
        "本地用 SQLite 保存配置与事件日志，例如设备 ID、阈值参数、历史上报记录。"
        "C 层 hub_db 操作数据库；Qt 的 Database 做薄封装给界面调用。"
        "即便短暂断网，关键事件也能先落盘，适合嵌入式场景。"
    )
    pdf.bullet("库文件通常在 build/bin/data/smart_hub.db 一带")
    pdf.bullet("可按时间清理过旧事件，避免磁盘涨满")

    # ===== 9 UI =====
    pdf.h1("9. 界面模块：Qt 主窗口")
    pdf.p("MainWindow 是「总装配车间」，把各模块的信号接在一起：")
    pdf.bullet("显示摄像头预览，叠加 NPU 检测框")
    pdf.bullet("展示 MQTT / 值守 / NPU 状态文字")
    pdf.bullet("上报测试事件按钮、关闭按钮")
    pdf.bullet("收到值守或 NPU 事件时亮屏、改标题、发 MQTT、写数据库")
    pdf.p(
        "显示后端可由 scripts/run.sh 选择：有桌面时常用 xcb；"
        "也可 linuxfb 直写帧缓冲。板端若缺中文字体，「门」等字可能缺字形，"
        "需安装雅黑/文泉驿，或由程序优先选择完整 CJK 字体。"
    )

    # ===== 10 Build =====
    pdf.add_page()
    pdf.h1("10. 编译、模型转换与板端运行")
    pdf.h2("10.1 板端编译要点")
    pdf.code(
        "cd ~/rk3566_hub\n"
        "mkdir -p build && cd build\n"
        "cmake .. -DHUB_ENABLE_RKNN=ON\n"
        "# 必须看到：Found librknnrt ... 且 HUB_HAVE_RKNN: 1\n"
        "cmake --build . -j$(nproc)\n"
        "ldd bin/rk3566_hub | grep rknn"
    )
    pdf.h2("10.2 模型文件放哪里")
    pdf.bullet("建议：~/rk3566_hub/models/yolov8n.rknn")
    pdf.bullet("或 export HUB_RKNN_MODEL=/绝对路径/yolov8n.rknn")
    pdf.h2("10.3 启动")
    pdf.code(
        "cd ~/rk3566_hub\n"
        "./scripts/run.sh\n"
        "# 会加载 hub.env，打印 UID/摄像头/模型路径等"
    )
    pdf.h2("10.4 PC 侧转换（摘要）")
    pdf.bullet("Ubuntu 虚拟机中用 rknn-toolkit2（版本对齐板端 runtime）")
    pdf.bullet("yolov8n.pt → onnx → yolov8n.rknn（可先关闭量化打通链路）")
    pdf.bullet("venv 不要建在 VMware hgfs 共享盘上")

    # ===== 11 FAQ =====
    pdf.h1("11. 常见问题排查")
    pdf.h3("摄像头黑屏/打不开")
    pdf.bullet("设备节点、权限、驱动枚举、格式是否支持 NV12")
    pdf.h3("花屏")
    pdf.bullet("stride 未处理；NV12/NV21 弄反；缓冲未正确 QBUF")
    pdf.h3("NPU 不工作")
    pdf.bullet("模型文件是否存在；HUB_HAVE_RKNN 是否为 1；ldd 是否有 librknnrt")
    pdf.bullet("toolkit 与 runtime 版本是否一致；初始化错误信息看界面 NPU 行")
    pdf.h3("MQTT 连不上")
    pdf.bullet("UID 是否配置；网络是否通；主题是否已在巴法云创建")
    pdf.h3("界面「门」字异常")
    pdf.bullet("中文字体缺字形；安装完整 CJK 字体并让 Qt 选用")

    # ===== 12 Interview =====
    pdf.add_page()
    pdf.h1("12. 面试可以怎么讲（30 秒 + 展开）")
    pdf.h2("30 秒版本")
    pdf.p(
        "我做了一个跑在 RK3566 上的门口值守终端「门卫视」。"
        "用 V4L2 采集 NV12 并预览；用帧差做亮屏息屏值守；"
        "把 YOLOv8n 转到 RKNN，在 NPU 上做行人检测；"
        "再通过 MQTT 把事件发到手机。整机在板端联调通过。"
    )
    pdf.h2("展开时按模块讲")
    pdf.bullet("V4L2：强调 mmap 环形缓冲与 QBUF/DQBUF，以及 stride")
    pdf.bullet("NPU：强调转换部署与后处理，不把训练故事说满")
    pdf.bullet("MQTT：主题分工 + JSON 信封 + 线程切回 UI")
    pdf.bullet("工程能力：CMake 找库、模型版本对齐、真机排障")
    pdf.h2("诚实边界（加分）")
    pdf.p(
        "编码落盘、完整人脸识别、ISP 调参等如果还没做，就明确说「当前重点是采集预览与检测联动，"
        "编码/识别是下一步」。比夸大更不容易在追问里翻车。"
    )

    pdf.ln(8)
    pdf.set_text_color(10, 80, 140)
    pdf._write("文档结束。建议对照源码阅读顺序：", size=12, line_h=8)
    pdf.set_text_color(0, 0, 0)
    pdf._write(
        "hub_v4l2_capture.c → hub_presence.c → rknn_engine.c / detector.cpp → "
        "hub_mqtt.c / hub_protocol.c → main_window.cpp → scripts/run.sh",
        size=11,
        line_h=6.5,
    )

    pdf.output(str(OUT_PDF))
    print(f"OK: {OUT_PDF}")


if __name__ == "__main__":
    build()
