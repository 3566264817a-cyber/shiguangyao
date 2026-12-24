# 拾光谣

一部写给外婆的国风剪纸动画 MV。4 分 08 秒，29 个镜头，7,465 帧，**每一帧都由这个仓库里的代码画出来**。

![成片画面](docs/film.jpg)

> 孩子，走累了别怕。等桂花开了，就回家。

## 自己画一遍

需要 Python 3.10+，以及字体 [Noto Serif SC](https://fonts.google.com/noto/specimen/Noto+Serif+SC)。

```bash
pip install -r requirements.txt
python render.py --start 218 --end 230    # 先画重逢那 12 秒
python render.py                          # 画完整部片子（无声）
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
anim/eng.py      画布、镜头、图层、纸的投影
anim/chars.py    四个角色
anim/props.py    桂花树、院门、灯笼
anim/scenes.py   29 个镜头
anim/mv.py       字幕、印章、合成
data/            歌词、曲风提示词、逐字时间轴
render.py        多进程渲染入口
```

歌曲音频不在仓库里。有音轨时可以用 `python render.py --audio song.mp3` 合成。

## 许可

代码使用 [MIT](LICENSE) 许可。歌词与成片画面仅供学习交流，转载请注明出自《拾光谣》。
