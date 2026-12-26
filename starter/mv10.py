"""10 秒起步模板：1 个参数化角色、1 个秋夜剪纸镜头、3 句逐字歌词。

    python starter/mv10.py                    # 1920x1080，300 帧 -> out/starter.mp4
    python starter/mv10.py --scale 0.5        # 960x540 快速预览
    python starter/mv10.py --preview          # 只出 4 张关键帧 PNG -> out/starter_preview/

只用到 anim/eng.py（画布、图层、投影）、anim/chars.py（角色参数表 SPEC）、
anim/props.py（天空、月亮、桂花树、灯笼……），不碰写死了 29 个镜头的
anim/scenes.py 和 anim/mv.py。把它复制一份改名，就是你自己的 MV 的第一个镜头。
"""
import argparse, json, math, os, shutil, subprocess, sys, time
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'anim'))
import eng                      # noqa: E402  画布与图层；W/H 在这里
from props import *             # noqa: E402,F401  会顺带载入 chars（SPEC、char）与 eng 的全部工具函数

FPS, SECONDS = 30, 10
NF = FPS * SECONDS
LYRICS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lyrics_timed.json')

# ---------- 角色：在参数表里加一行，就是一个新角色 ----------
# 以 'young' 的体型为底，换一身朱砂红外衣；所有镜头只写 char(c, 'me', ...)
SPEC['me'] = dict(SPEC['young'], top=rgb('#C8402F'), top_d=rgb('#9E2C22'), floral=False, scarf=True)

# ---------- 歌词：只读时间轴文件，镜头里不写任何时刻 ----------
def load_lines(path):
    with open(path, encoding='utf-8') as fh:
        d = json.load(fh)
    out = []
    for L in d:
        chs = []
        for u in L['chars']:
            txt = ''.join(ch for ch in u['c'] if ch not in ' ()（）')
            for k, ch in enumerate(txt):
                chs.append((ch, u['s'] + (u['e'] - u['s']) * k / len(txt)))
        if chs:
            out.append([chs, chs[0][1], L['end']])
    for a, b in zip(out, out[1:]):
        a[2] = min(a[2] + 0.7, b[1] - 0.65)      # 上一句在下一句开口前淡出完毕，两句不叠字
    if out:
        out[-1][2] += 1.0
    return out


_glyph = {}
def glyph(ch, size):
    if (ch, size) not in _glyph:
        def f(c):
            c.select_font_face('Noto Serif SC', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(size)
            xb, yb, w, h, _, _ = c.text_extents(ch)
            c.move_to(size * 0.6 - xb - w / 2, size * 0.6 - yb - h / 2); c.text_path(ch)
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*rgb('#3A2216'), 0.85)
            c.set_line_width(size * 0.13); c.stroke_preserve()
            c.set_source_rgb(*rgb('#FFF4DE')); c.fill()
        _glyph[ch, size] = bake(size * 1.2, size * 1.2, f, sh=(2, 4, 4, 0.45), pad=20)
    return _glyph[ch, size]


def lyrics(c, t, lines, size=60, sp=1.12, y=978):
    for chs, s, e in lines:
        if t < s - 0.2 or t > e + 0.5:
            continue
        la = clamp((e + 0.5 - t) / 0.5); x0 = W / 2 - (len(chs) - 1) * size * sp / 2
        for k, (ch, cs) in enumerate(chs):
            p = seg(t, cs - 0.12, cs + 0.28)
            if p <= 0:
                continue
            px = x0 + k * size * sp
            hl = clamp(1 - (t - cs) / 0.9) if t >= cs else p
            if hl > 0:
                glow(c, px, y, size * 0.9, rgb('#FFC24A'), 0.32 * hl * la)
            put(c, glyph(ch, size), px - size * 0.6, y - size * 0.6, sc=lerp(1.45, 1.0, eob(p)),
                ax=size * 0.6, ay=size * 0.6, op=clamp(p * 2) * la)


# ---------- 镜头：s_xxx(cv, t, u)，5 层景深从远到近 ----------
NIGHT = [rgb('#1F2250'), rgb('#3E2F6E'), rgb('#7A4C7E'), rgb('#C98A7A')]
TREE = Tree(seed=21, scale=1.05, nclus=16)
S = 1.0          # 输出缩放；--scale 0.5 时变成 0.5，镜头里的坐标仍按 1920x1080 写


def L(fn):
    """把按 1920x1080 写的绘制函数缩放到当前输出尺寸。"""
    def g(c):
        c.scale(S, S); fn(c)
    return g


def sh(dx, dy, blur, a):
    return (dx * S, dy * S, blur * S, a)


def s_night(cv, t, u):
    """秋夜：她提着灯笼走过桂花树下，月亮慢慢升起。u 是镜头内的时间（秒）。"""
    cv.cam = (lerp(-60, 60, eio(u / SECONDS)) * S, 0, lerp(1.0, 1.08, eio(u / SECONDS)))
    walk_x = lerp(260, 1180, eio(seg(u, 0.6, 9.6)))

    def far(c):                                            # 第 1 层 天空：只画不投影，几乎不随镜头动
        sky(c, NIGHT, -500, 900)
        starfield(c, t, n=110, seed=5, y1=520)
        moon(c, 1480, lerp(330, 210, eout(u / SECONDS)), 58)
        for k, (x, y, s) in enumerate([(300, 160, 1.0), (1100, 90, 0.8)]):
            cloud(c, x + u * (8 + 3 * k), y, s, col=rgb('#5A4A86'), a=0.75)
    cv.draw(L(far), 0.15)

    def hills(c):                                          # 第 2 层 远山
        ridge(c, 640, 90, 4, rgb('#3A3266'), freq=0.003)
        ridge(c, 690, 60, 9, rgb('#2E2A56'), freq=0.005)
    cv.layer(L(hills), 0.35, sh=sh(0, 4, 8, 0.25))

    def village(c):                                        # 第 3 层 屋顶与窗光
        for k, x in enumerate(range(-300, 2300, 260)):
            h = 90 + 40 * math.sin(k * 1.7)
            c.rectangle(x, 760 - h, 210, h + 300); paper(c, rgb('#3B2F4E'))
            roof(c, x + 20, x + 190, 760 - h, 38, col=rgb('#2A2238'), overhang=18, curl=10)
            lattice(c, x + 80, 760 - h + 20, 50, 30, lit=clamp(u - 1 - k * 0.3), col=rgb('#2A2238'))
    cv.layer(L(village), 0.55, sh=sh(0, 6, 10, 0.3))

    def tree(c):                                           # 第 4 层 桂花树
        TREE.draw(c, 1460, 930, t, wind=1.1)
    cv.layer(L(tree), 0.8, sh=sh(10, 14, 14, 0.4))

    def main(c):                                           # 第 5 层 地面与人物（主层，depth=1）
        ground(c, 930, rgb('#5A4A44'))
        hold = lambda c, x, y: lantern(c, x, y + 46, 0.55, t, ph=1.0, lit=1.0, string=46)
        char(c, 'me', walk_x, 930, s=1.5, t=t, dist=walk_x - 260, hands=[(-30, -110), (34, -128)],
             hold=hold, mouth='sing' if u > 1.2 else 'smile', wind=0.6)
    cv.layer(L(main), 1.0, sh=sh(6, 10, 12, 0.4))

    cv.draw(L(lambda c: petals(c, t, n=26, seed=3, wind=30, a=0.9)), 1.25)   # 前景飘落的桂花


# ---------- 合成 ----------
_cv = _post = _lines = None


def setup(scale, lyrics_path):
    global S, _cv, _post, _lines
    S = scale
    eng.W, eng.H = round(1920 * S), round(1080 * S)        # Canvas 按这个尺寸分配画布
    _cv = eng.Canvas()
    w, h = eng.W, eng.H
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h / 2) / (h * 0.7)) ** 2
    _post = (1 - 0.3 * (np.clip(d, 0, 1.6) / 1.6) ** 1.6)[:, :, None]   # 暗角
    _lines = load_lines(lyrics_path)


def frame(fi):
    t = fi / FPS
    cv = _cv
    cv.clear(); cv.cam = (0, 0, 1.0)
    s_night(cv, t, t)
    c = cv.ctx; c.save(); c.scale(S, S); lyrics(c, t, _lines); c.restore()
    img = cv.array()[:, :, :3].astype(np.float32) * _post
    img *= clamp(t / 0.8) * clamp((SECONDS - t) / 1.0)     # 淡入淡出
    return np.ascontiguousarray(img.astype(np.uint8))


def frame_bytes(fi):
    return frame(fi).tobytes()


def save_png(bgr, path):
    h, w = bgr.shape[:2]
    buf = np.empty((h, w, 4), np.uint8); buf[:, :, :3] = bgr; buf[:, :, 3] = 255
    cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_RGB24, w, h, w * 4).write_to_png(path)


def find_ffmpeg():
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def main():
    # chars.py 的自动眨眼用了 hash(kind)，它每个进程都不同；固定种子，各个渲染进程的眨眼节奏才一致
    if os.environ.get('PYTHONHASHSEED') != '0':
        env = dict(os.environ, PYTHONHASHSEED='0')
        sys.exit(subprocess.call([sys.executable, os.path.abspath(__file__)] + sys.argv[1:], env=env))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--scale', type=float, default=1.0, help='输出缩放，0.5 = 960x540')
    ap.add_argument('--preview', action='store_true', help='只输出 4 张关键帧 PNG')
    ap.add_argument('--lyrics', default=LYRICS, help='逐字时间轴，默认 starter/data/lyrics_timed.json')
    ap.add_argument('--workers', type=int, default=max(1, min(8, (os.cpu_count() or 4) // 2)))
    ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'starter.mp4'))
    a = ap.parse_args()
    if not 0.1 <= a.scale <= 1.0:
        ap.error('--scale 取 0.1 到 1.0')
    t0 = time.time()

    if a.preview:
        setup(a.scale, a.lyrics)
        d = os.path.join(ROOT, 'out', 'starter_preview'); os.makedirs(d, exist_ok=True)
        for t in (1.5, 4.5, 7.5, 9.2):
            p = os.path.join(d, f'f_{t:05.2f}.png'); save_png(frame(round(t * FPS)), p)
            print('->', os.path.relpath(p, ROOT))
        print(f'用时 {time.time() - t0:.1f} 秒')
        return

    out = os.path.abspath(a.out); os.makedirs(os.path.dirname(out), exist_ok=True)
    w, h = round(1920 * a.scale), round(1080 * a.scale)
    w, h = w - w % 2, h - h % 2
    if (w, h) != (round(1920 * a.scale), round(1080 * a.scale)):
        ap.error('--scale 需让宽高都是偶数，例如 0.5 或 0.25')
    ff = subprocess.Popen([find_ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                           '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                           '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(a.workers, initializer=setup, initargs=(a.scale, a.lyrics)) as pool:
        for k, b in enumerate(pool.imap(frame_bytes, range(NF), chunksize=4)):
            ff.stdin.write(b)
            if k % 60 == 0:
                print(f'{k}/{NF}', flush=True)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg 编码失败')
    print(f'{NF} 帧，{w}x{h}，用时 {time.time() - t0:.1f} 秒 -> {os.path.relpath(out, ROOT)}')


if __name__ == '__main__':
    main()
