![《拾光谣》AI 国风剪纸动画 MV · 开源代码引擎](docs/cover.png)

# 拾光谣

**《拾光谣》的每一帧都是代码画的。这里有它的全部源码，也有从一首歌到一部代码动画 MV 的完整开源工作流，照着做就能做出你自己的。**

一部写给外婆的国风剪纸 AI 动画 MV。4 分 08 秒，29 个镜头，7,465 帧。

> 孩子，走累了别怕。等桂花开了，就回家。

<table>
<tr>
<th width="50%">▶ 重画《拾光谣》</th>
<th width="50%">✂ 做你自己的 MV</th>
</tr>
<tr>
<td>

```bash
pip install -r requirements.txt
python render.py --start 218 --end 230
```

先画重逢那 12 秒，输出 `out/shiguangyao.mp4`。

</td>
<td>

```bash
python starter/mv10.py
```

10 秒、300 帧的起步模板，输出 `out/starter.mp4`。然后打开 [`WORKFLOW.md`](WORKFLOW.md)。

</td>
</tr>
</table>

需要 Python 3.10+ 和字体 [Noto Serif SC](https://fonts.google.com/noto/specimen/Noto+Serif+SC)。不需要显卡。

## AI 协同与渲染技术栈

| 环节 | 核心工具 / 引擎 | 作用 |
| :--- | :--- | :--- |
| **剧本 · 分镜 · 代码引擎** | **Kimi K3** | 驱动 29 个镜头脚本、角色参数骨架与 7,465 帧逐帧动画代码 |
| **原创词曲与人声** | **MiniMax Music（海螺音乐）** | 74 BPM 编曲设定、新国风抒情民谣 × 江南童谣语感 |
| **矢量绘制与剪纸光学** | **Python + PyCairo + OpenCV** | 5 层剪纸景深、1/4 降采样高斯投影与宣纸纤维后期 |
| **并发编码与音画封装** | **FFmpeg** | 多进程内存管道直编 `libx264 (CRF17)`、无损拼接与 `AAC 320k` 混流 |

![成片画面](docs/film.jpg)

## 五步工作流

![从一首歌到一部代码动画 MV：五步工作流](docs/workflow.png)

| 步骤 | 做什么 | 提示词 / 工具 |
| --- | --- | --- |
| **1 词曲与风格** | 写歌词和分镜，拆五栏曲风提示词，生成歌曲 | [`prompts/01_lyrics.md`](prompts/01_lyrics.md)、[`prompts/02_style.md`](prompts/02_style.md) |
| **2 逐字时间轴** | 记下每个字开口的时刻，校验重叠与顺序，`--shift` 微调 | [`tools/check_timing.py`](tools/check_timing.py) |
| **3 引擎与镜头** | 一张角色参数表，一句歌词一个镜头函数 `s_xxx(cv, t, u)` | [`prompts/03_engine.md`](prompts/03_engine.md)、[`prompts/04_shot.md`](prompts/04_shot.md)、[`AGENTS.md`](AGENTS.md) |
| **4 抽帧精修** | 定位到帧，只改几行，修改前后左右对比 | [`tools/preview.py`](tools/preview.py)、[`prompts/05_fix.md`](prompts/05_fix.md) |
| **5 渲染封装** | 多进程 CPU 逐帧渲染，FFmpeg 拼接混音 | [`render.py`](render.py) |

每一步的输入、命令、产出和验收标准见 [`WORKFLOW.md`](WORKFLOW.md)。让 AI 编码助手改这个仓库之前，先让它读 [`AGENTS.md`](AGENTS.md)。

## 渲染整部片子

```bash
python render.py                          # 整部片子（无声） -> out/shiguangyao.mp4
python render.py --audio song.mp3         # 配上你自己的音轨
```

不需要显卡。24 线程的电脑，12 秒的片段不到半分钟就能画完。

## 换成你的外婆

人物不是一张张图，而是一张参数表。打开 [`anim/chars.py`](anim/chars.py)，找到 `SPEC`：

```python
'gma': dict(r=39, leg=56, torso=70, top=rgb('#3D4B8E'), hair='bun', ...)
```

把 `top` 改成她常穿的颜色，再渲染一次，全片每个镜头里的外婆都会一起换。

![改一个颜色，四个镜头一起变](docs/one-line.jpg)

## 它解决的三件事

| 难在哪 | 怎么做 | 代码 |
| --- | --- | --- |
| **认得出**：同一个人，换个镜头就变样 | 每个角色只有一份参数，所有镜头共用 | `SPEC`，`anim/chars.py` |
| **动得对**：胳膊像折断的筷子 | 给定手的位置，算出肘该在哪，并让它自然下垂 | `ik()`、`_arm_elbow()`、`_draw_arm()` |
| **跟得上**：字幕和歌声对不齐 | 每个字都记录开口的时刻，画面按表走 | `data/lyrics_timed.json`、`lyrics()` |

![修改前与修改后](docs/before-after.jpg)

## 目录

```
anim/eng.py               画布、镜头、图层、纸的投影
anim/chars.py             四个角色
anim/props.py             桂花树、院门、灯笼
anim/scenes.py            29 个镜头
anim/mv.py                字幕、印章、合成
anim/test_chars.py        角色总览图
data/                     歌词、曲风提示词、逐字时间轴
render.py                 多进程渲染入口
WORKFLOW.md               五步工作流手册
AGENTS.md                 给 AI 编码助手的仓库地图与开发规则
prompts/01_lyrics.md      歌词与分镜提示词
prompts/02_style.md       编曲风格提示词
prompts/03_engine.md      剪纸引擎提示词
prompts/04_shot.md        镜头函数提示词
prompts/05_fix.md         局部精修提示词
tools/check_timing.py     逐字时间轴校验与微调
tools/preview.py          抽帧、联系表、修改前后对比
starter/mv10.py           10 秒起步模板
starter/data/             起步模板的 3 句歌词与逐字时间轴
docs/                     封面、成片截图、对比图、工作流图
```

歌曲音频不在仓库里。有音轨时可以用 `python render.py --audio song.mp3` 合成。所有渲染产物都写在 `out/`，不会进入版本库。

## 许可

代码使用 [MIT](LICENSE) 许可。歌词与成片画面仅供学习交流，转载请注明出自《拾光谣》。
