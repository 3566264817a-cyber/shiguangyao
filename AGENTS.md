# AGENTS.md

写给读这个仓库的 AI 编码助手（Kimi K3、DeepSeek 或其他通用大语言模型）。动手前先读完这一页。

《拾光谣》是一部 4 分 08 秒、29 个镜头、7,465 帧的剪纸风格动画 MV，每一帧都由 Python + PyCairo + NumPy + OpenCV 在 CPU 上画出来，FFmpeg 负责编码与拼接。没有显卡要求，没有素材图片，画面里的一切都是代码。

## 仓库地图

```
render.py              多进程渲染入口：把帧区间分给多个 anim/mv.py 子进程，再用 FFmpeg 无损拼接、可选混音
anim/eng.py            画布 Canvas、图层 layer()、景深相机、1/4 降采样投影、bake()/put() 贴图、ik()、缓动函数
anim/chars.py          角色参数表 SPEC 与 char()：四个角色的外观、走路、坐姿、背影、手臂 IK
anim/props.py          天空、日月、山脊、桂花树 Tree、院门、灯笼、窗格、花瓣粒子
anim/scenes.py         29 个镜头函数 s_xxx(cv, t, u)，用 @shot(t0, t1, xf) 注册到时间线
anim/mv.py             读逐字时间轴、字幕、印章、镜头切换与交叉淡化、暗角与纸纹后期；命令行 png / sheet / video
anim/test_chars.py     角色总览图 -> out/chars.png
data/lyrics.txt        带 [段落 - 提示] 标记的歌词
data/style.txt         MiniMax Music（海螺音乐）曲风提示词
data/lyrics_timed.json 逐字时间轴，43 句
tools/check_timing.py  时间轴校验与 --shift 微调（只用标准库）
tools/preview.py       抽帧、联系表、before/after 对比（调用 anim/mv.py 的 frame()，不改它）
starter/mv10.py        10 秒起步模板：只用 eng / chars / props
prompts/01–05          五步工作流的提示词模板
out/                   所有渲染产物，已被 .gitignore 忽略
```

模块之间是平铺导入：`anim/` 目录被加进 `sys.path`，`props` 里 `from chars import *`，`chars` 里 `from eng import *`。新脚本要用引擎时照 `starter/mv10.py` 的写法，把 `anim/` 加进 `sys.path` 后 `import eng` 并 `from props import *`。

## 开发铁律

### 1. 角色外观只有一个参数源：`SPEC`

- 角色的体型、颜色、发型、配饰全部写在 `anim/chars.py` 的 `SPEC` 里，镜头中只写 `char(c, 'gma', x, y, ...)`。
- 禁止在镜头函数里出现角色的颜色值或体型数字。要换装、要新角色，就在 `SPEC` 加一行，例如 `SPEC['me'] = dict(SPEC['young'], top=rgb('#C8402F'))`。
- 道具的颜色可以写在道具函数里；只有角色受这条限制。

### 2. 镜头函数统一签名 `s_xxx(cv, t, u)`

- `t` 是全片时间，`u` 是镜头内时间（`t - t0`）。动画节奏用 `u` 配合 `seg()`、`eio()` 写。
- 用 `@shot(t0, t1, xf)` 注册，`xf` 是从上一个镜头交叉淡入的秒数。
- 绘制顺序固定为 5 层景深：天空 `cv.draw(depth≈0.1–0.15)` → 远景 `cv.layer(0.25–0.35)` → 中景 `cv.layer(0.55–0.75)` → 近景 `cv.layer(0.8–0.9)` → 主层 `cv.layer(1.0)`，之后才是 `depth > 1` 的前景粒子。
- 投影只由 `Canvas.layer(fn, depth, sh=(dx, dy, blur, alpha))` 生成：alpha 降采样到 1/4，模糊后放大回原尺寸。不要在镜头里手画阴影，也不要绕过 `layer()` 做全尺寸模糊。
- 同一个 `t` 必须画出同一帧：随机数一律用 `random.Random(固定种子)`，不用全局 `random` 或时间戳。
- 已知例外：`char()` 的自动眨眼用了 `hash(kind)`，Python 每个进程的字符串哈希都不同，眨眼时刻会随进程变化。`tools/preview.py` 和 `starter/mv10.py` 会自动以 `PYTHONHASHSEED=0` 重新启动自己；用 `render.py` 需要逐字节可复现的成片时，先设置环境变量 `PYTHONHASHSEED=0`（PowerShell：`$env:PYTHONHASHSEED='0'`）。

### 3. 时间轴铁律：字幕时刻只来自 `data/lyrics_timed.json`

- 字幕由 `anim/mv.py` 的 `lyrics()` 按逐字时间轴统一叠加，镜头函数里不画字幕，也不写死任何字的出现时刻。
- 新镜头的起止秒数要能说清对应时间轴里哪一句的 `start`。原有 29 个镜头的 `@shot` 边界是对着时间轴手工定下的数字，改歌之后要一起重对。
- 改时间轴先跑 `python tools/check_timing.py`，用 `--shift` 输出到 `out/` 下检查，确认后才覆盖原文件。
- `anim/mv.py` 的 `load_lines()` 会跳过第 21、38 句（从 0 数）。第 21 句是对齐工具把「才想起你说 别哭」多切出的一份，与前后两句重叠；第 38 句是 0.24 秒的和声碎片「(在我身旁)」，与第 37、39 句同一刻开口。

### 4. 局部精修铁律

1. 先用 `tools/preview.py --sheet` 找到问题帧，再用 `--at <时刻> --tag before` 固定复验时刻。
2. 只改出问题的那个函数，改动行数越少越好；不顺手重构，不改无关镜头。
3. 改完用同一组时刻 `--tag after`，再 `--compare`。红色差异只能出现在问题区域。
4. 改了 `anim/eng.py`、`anim/chars.py`、`anim/props.py` 这类公共代码时，列出所有调用它的镜头，各抽一帧复验。

### 5. 不要动的东西

- 除非任务明确要求，不修改 `render.py`、`anim/`、`data/` 下的现有文件；新功能放进 `tools/`、`starter/` 或新文件。
- 依赖只有 `requirements.txt` 里的 pycairo、numpy、opencv-python、imageio-ffmpeg，不新增依赖。
- 渲染产物一律写到 `out/`，不要提交图片、视频或音频。

## 常用验证命令

| 目的 | 命令 | 通过标准 |
| --- | --- | --- |
| 安装依赖 | `pip install -r requirements.txt` | 无报错；另需系统字体 Noto Serif SC |
| 原片渲染链路 | `python render.py --start 218 --end 220` | 输出 60 帧到 `out/shiguangyao.mp4` |
| 角色总览 | `python anim/test_chars.py` | `out/chars.png` 中角色无断臂、反关节 |
| 时间轴校验 | `python tools/check_timing.py data/lyrics_timed.json` | 读懂每条 `[错误]`；新时间轴应为 0 错误 |
| 模拟 mv.py 的跳句 | `python tools/check_timing.py --skip 21 38` | 只剩确实要处理的问题 |
| 时间微调 | `python tools/check_timing.py --shift 0:6 -1.3` | 结果写到 `out/lyrics_timed.shifted.json`，原文件不变 |
| 单帧 | `python tools/preview.py --at 218.5 222` | `out/preview/f_0218.50.png` 等 |
| 联系表 | `python tools/preview.py --sheet 218-230:1` | 3 列拼图，每格标时刻与镜头名 |
| 修改前后对比 | `--at <时刻> --tag before` → 改代码 → `--at <时刻> --tag after` → `--compare` | 差异框落在问题区域 |
| 起步模板 | `python starter/mv10.py`（加 `--scale 0.5` 更快，`--preview` 只出关键帧） | `out/starter.mp4`，10 秒，300 帧 |
| 混音成片 | `python render.py --audio song.mp3` | 音轨不在仓库里，需自备 |
