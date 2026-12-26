# 03 · 搭建参数化剪纸引擎

**用在哪一步**：[WORKFLOW.md](../WORKFLOW.md) 第 3 步的前半段。
**交给谁**：任意 AI 编码助手。开始前先让它读 [`AGENTS.md`](../AGENTS.md)。
**产出**：画布与图层（对应 `anim/eng.py`）、角色参数表与骨架（对应 `anim/chars.py`）、常用道具（对应 `anim/props.py`），外加一张角色总览图。

如果你直接在本仓库上做新片子，这一步可以跳过：引擎已经写好，从 [`starter/mv10.py`](../starter/mv10.py) 开始改即可。这份提示词用于从零重写引擎，或者把同样的结构移植到别的画风。

---

## 本仓库引擎的五个关键设计

| 设计 | 在哪里 | 作用 |
| --- | --- | --- |
| 画布 `Canvas` 与图层 `layer(fn, depth, sh)` | `anim/eng.py` | 每一层先画到单独的透明图层上，再取它的 alpha 做投影，最后叠回主画布 |
| 1/4 降采样投影 | `Canvas.layer()` | alpha 缩到 1/4 尺寸后做高斯模糊，再放大 4 倍、偏移 `(dx, dy)` 画在图层下面，得到剪纸贴在纸上的软阴影；模糊只在 1/16 的像素上计算，所以很快 |
| 景深相机 `cam=(x, y, zoom)` | `Canvas.apply_cam()` | 每层按 `depth` 缩放镜头位移和缩放量：`depth=0.15` 的天空几乎不动，`depth=1.3` 的前景花瓣移动最快 |
| 预烘焙 `bake()` / `put()` | `anim/eng.py` | 桂花簇、字形这类每帧都要画、但形状不变的东西，先连阴影一起画成小贴图，之后每帧只贴图 |
| 参数表 `SPEC` + 两段式 IK | `anim/chars.py` | 角色外观全写在 `SPEC` 里；给定手脚位置，`ik()` 算出肘和膝，`_arm_elbow()` 让肘自然下垂，`_draw_arm()` 用二次贝塞尔画出柔软的袖子 |

---

## 提示词模板（复制后填空）

```text
请用 Python + PyCairo + NumPy + OpenCV 写一个 2D 剪纸动画引擎，输出 1920x1080、30 fps 的逐帧画面。
不用 GPU，不用任何游戏引擎或 3D 软件。分三个文件：eng.py、chars.py、props.py。

【eng.py：画布与图层】
1. 全局 W, H = 1920, 1080；工具函数 rgb('#RRGGBB')、mix、clamp、lerp、seg(t, a, b)、ease / eio / eout / eob 缓动。
2. class Canvas：
   - cam = (cx, cy, zoom)；apply_cam(ctx, depth) 以画面中心为原点，缩放 1+(zoom-1)*depth，平移 -cx*depth, -cy*depth。
   - draw(fn, depth)：直接画到主画布，不投影（用于天空、光斑、前景粒子）。
   - layer(fn, depth, sh=(dx, dy, blur, alpha))：先画到透明图层；取 alpha 缩到 W/4 x H/4，
     GaussianBlur(sigma=blur/4)，乘 alpha，按暖棕色 (B,G,R)=(14,24,48) 上色，放大 4 倍并偏移 (dx, dy) 画到主画布，再把图层本身叠上去。
   - array() 返回 H x W x 4 的 uint8（BGRA）。
3. bake(w, h, fn, sh) 把一个不变的形状连同阴影烘焙成贴图；put(ctx, baked, x, y, sc, rot) 贴到画面上。
4. paper(ctx, color)：填色并描一圈半透明的浅色边，模拟剪纸毛边。
5. ik(sx, sy, tx, ty, a, b, bend)：两段骨骼反解，返回中间关节坐标。

【chars.py：角色】
1. SPEC 字典，每个角色一行，字段至少包括：
   r（头半径）、leg、torso、sw（肩宽）、hw（下摆宽）、top / top_d（上衣及暗部）、bottom、leg_c、shoe、
   hair（bob / long / bun / braid）、scarf（是否围巾）、arm=(上臂, 前臂)、limb（四肢粗细）。
   我的角色是：________（粘贴第 1 步的角色列表，每人一行）
2. char(ctx, kind, x, y, s, t, walk=None, dist=None, face=1, back=False, sit=False, hands=None, feet=None,
        eyes='open', mouth='smile', tilt=0, look=0, wind=0.3, hold=None)
   - (x, y) 是脚底中心；所有尺寸只从 SPEC[kind] 读取，函数里不允许出现具体角色的颜色。
   - dist 给出走过的距离时，按步幅自动算出双脚落点（落地脚不打滑），双臂与腿反相摆动。
   - hands / feet 给出局部坐标时，用 ik 求肘、膝；肘的方向要符合重力：手伸向侧面或高处时肘下垂，手自然下垂时肘略向外。
   - 手臂用「肩 → 柔化后的肘 → 手」的二次贝塞尔画成一条圆头粗线，不要画成两段直线。
   - back=True 画背影：只露出后脑头发、袖口和手；sit=True 且 back=True 时腿藏在身体后面，不画。
3. 自动眨眼、呼吸起伏（t 的正弦），全部由 t 驱动，同一个 t 必须画出同一帧。

【props.py：道具】
sky（竖直渐变）、sun、moon、cloud、starfield、ridge（噪声山脊）、ground、Tree（桂花树，树冠簇用 bake 预烘焙，随风微转）、
lantern、gate、wall、roof、lattice（窗格，可点亮）、petals（飘落的桂花粒子）。全部用 paper() 上色。

【验收脚本】
写一个 test_chars.py：在暖米色背景上画出 SPEC 里的全部角色，至少包括正面站立、走路、坐着、背影四种姿态，存成 out/chars.png。
```

## 验收

- `python anim/test_chars.py`（或你自己的验收脚本）能跑通，`out/chars.png` 里每个角色正面、走路、坐姿、背影都没有断臂、反关节、穿模。
- 在 `SPEC` 里改一个角色的 `top`，重画一次，所有姿态的上衣颜色一起变；其他代码一行都不用改。
- 同一个 `t` 连续渲染两次，像素完全一致（第 4 步的对比复验依赖这一点）。
