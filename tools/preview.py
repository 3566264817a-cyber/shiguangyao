"""抽帧预览与修改前后对比：直接调用 anim/mv.py 的 frame(t)，不改动它。

    python tools/preview.py --at 218.5 222                  # 单帧 PNG
    python tools/preview.py --sheet 218-230:1               # 起-止:步长，3 列联系表
    python tools/preview.py --at 218.5 222 --tag before     # 改代码前先存一组
    python tools/preview.py --at 218.5 222 --tag after      # 改完再存同一组
    python tools/preview.py --compare                       # 左右对比图 + 像素差异高亮图

所有文件写到 out/preview/（已被 .gitignore 忽略），可用 --dir 改位置。
--compare 默认比较 before 与 after 两个标签下同名的帧，也可写成 --compare A B。
只依赖 requirements.txt 里已有的 pycairo 与 numpy。
"""
import argparse, glob, os, re, sys, time

import cairo
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANIM = os.path.join(ROOT, 'anim')
FONT = 'Noto Sans SC'
_mv = None


def mv():
    """第一次用到时才导入 anim/mv.py（会加载全部 29 个镜头，约 1 秒）。"""
    global _mv
    if _mv is None:
        sys.path.insert(0, ANIM)
        import mv as m
        _mv = m
    return _mv


# ---------- numpy <-> cairo ----------
def to_surface(bgr):
    h, w = bgr.shape[:2]
    buf = np.empty((h, w, 4), np.uint8)
    buf[:, :, :3] = bgr
    buf[:, :, 3] = 255
    return cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_RGB24, w, h, w * 4)  # pycairo 持有 buf 的引用


def to_array(surf):
    surf.flush()
    h, w, st = surf.get_height(), surf.get_width(), surf.get_stride()
    a = np.ndarray((h, st // 4, 4), np.uint8, surf.get_data())[:, :w, :3]
    return a.copy()


def load_png(path):
    return to_array(cairo.ImageSurface.create_from_png(path))


def save_png(bgr, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    to_surface(np.ascontiguousarray(bgr)).write_to_png(path)


def resize(bgr, w, h):
    src = to_surface(np.ascontiguousarray(bgr))
    out = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    c = cairo.Context(out)
    c.scale(w / src.get_width(), h / src.get_height())
    c.set_source_surface(src, 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint()
    return to_array(out)


def label(bgr, text, size=26, pad=10, bg=(0.10, 0.08, 0.07, 0.72), fg=(1, 0.96, 0.88)):
    surf = to_surface(np.ascontiguousarray(bgr))
    c = cairo.Context(surf)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    ext = c.text_extents(text)
    c.rectangle(0, 0, ext.x_advance + pad * 2, size + pad * 2)
    c.set_source_rgba(*bg)
    c.fill()
    c.move_to(pad, pad + size * 0.86)
    c.set_source_rgb(*fg)
    c.show_text(text)
    return to_array(surf)


# ---------- 渲染 ----------
def parse_times(vals):
    out = []
    for v in vals:
        try:
            out.append(float(v))
        except ValueError:
            sys.exit(f'时刻必须是秒数，收到「{v}」')
    return out


def parse_range(spec):
    m = re.fullmatch(r'\s*([\d.]+)\s*-\s*([\d.]+)\s*(?::\s*([\d.]+))?\s*', spec)
    if not m:
        sys.exit(f'--sheet 写成 起-止:步长，例如 218-230:1，收到「{spec}」')
    a, b, st = float(m.group(1)), float(m.group(2)), float(m.group(3) or 1)
    if b < a or st <= 0:
        sys.exit('--sheet 需要 止 >= 起，步长 > 0')
    n = int(round((b - a) / st + 1e-9)) + 1
    if n > 60:
        sys.exit(f'一张联系表最多 60 格，现在是 {n} 格，请加大步长')
    return [round(a + k * st, 3) for k in range(n)]


def render(t):
    m = mv()
    if not 0 <= t < m.DUR:
        sys.exit(f'{t}s 超出片长 0–{m.DUR}s')
    t0 = time.time()
    im = m.frame(t)
    return im, time.time() - t0


def shot_name(t):
    for t0, t1, fn, _ in mv().SHOTS:
        if t0 <= t < t1:
            return fn.__name__
    return mv().SHOTS[-1][2].__name__


def fname(t):
    return f'f_{t:07.2f}.png'


def do_at(times, d):
    for t in times:
        im, dt = render(t)
        p = os.path.join(d, fname(t))
        save_png(im, p)
        print(f'{t:8.2f}s  {shot_name(t):<12} {dt:5.2f}s  -> {os.path.relpath(p, ROOT)}')


def do_sheet(spec, d, cols=3, tw=640, th=360):
    times = parse_range(spec)
    tiles = []
    for t in times:
        im, dt = render(t)
        print(f'{t:8.2f}s  {shot_name(t):<12} {dt:5.2f}s')
        tiles.append(label(resize(im, tw, th), f'{t:.2f}s  {shot_name(t)}', size=18, pad=7))
    while len(tiles) % cols:
        tiles.append(np.full((th, tw, 3), 40, np.uint8))
    sheet = np.vstack([np.hstack(tiles[k:k + cols]) for k in range(0, len(tiles), cols)])
    p = os.path.join(d, f'sheet_{times[0]:g}-{times[-1]:g}.png')
    save_png(sheet, p)
    print(f'{len(times)} 格联系表 -> {os.path.relpath(p, ROOT)}')


# ---------- 对比 ----------
def diff_mask(a, b, thr):
    return np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2) > thr


def highlight(after, mask):
    """把修改后的画面压暗去色，改动过的像素涂成朱砂红，再框出改动范围。"""
    gray = after.mean(axis=2, keepdims=True) * 0.35 + 30
    out = np.repeat(gray, 3, axis=2).astype(np.uint8)
    out[mask] = (48, 50, 215)  # BGR
    surf = to_surface(out)
    if mask.any():
        ys, xs = np.nonzero(mask)
        c = cairo.Context(surf)
        c.rectangle(xs.min() - 6, ys.min() - 6, xs.max() - xs.min() + 12, ys.max() - ys.min() + 12)
        c.set_source_rgb(0.96, 0.78, 0.30)
        c.set_line_width(4)
        c.stroke()
    return to_array(surf)


def do_compare(base, ta, tb, times, thr):
    da, db = os.path.join(base, ta), os.path.join(base, tb)
    fa = {os.path.basename(p) for p in glob.glob(os.path.join(da, 'f_*.png'))}
    fb = {os.path.basename(p) for p in glob.glob(os.path.join(db, 'f_*.png'))}
    names = sorted(fa & fb)
    if times:
        names = [n for n in names if n in {fname(t) for t in times}]
    if not names:
        sys.exit(f'{os.path.relpath(da, ROOT)} 和 {os.path.relpath(db, ROOT)} 里没有同名的帧。'
                 f'先分别运行 --at <时刻> --tag {ta} 与 --tag {tb}')
    od = os.path.join(base, 'compare')
    total = 0
    for n in names:
        a, b = load_png(os.path.join(da, n)), load_png(os.path.join(db, n))
        if a.shape != b.shape:
            print(f'{n}: 尺寸不同 {a.shape} / {b.shape}，跳过')
            continue
        m = diff_mask(a, b, thr)
        h, w = a.shape[:2]
        half = (w // 2, h // 2)
        side = np.hstack([label(resize(a, *half), f'修改前 · {ta}'), label(resize(b, *half), f'修改后 · {tb}')])
        stem = n[2:-4]
        when = f'{float(stem):.2f}s'
        p1, p2 = os.path.join(od, f'cmp_{stem}.png'), os.path.join(od, f'diff_{stem}.png')
        save_png(side, p1)
        pct = 100 * m.mean()
        if m.any():
            ys, xs = np.nonzero(m)
            box = f'改动范围 x {xs.min()}–{xs.max()}, y {ys.min()}–{ys.max()}'
        else:
            box = '两帧逐像素一致'
        save_png(label(highlight(b, m), f'{when}  改动像素 {pct:.2f}%  {box}', size=28), p2)
        total += int(m.sum())
        print(f'{when:>8}  改动像素 {int(m.sum()):>8} ({pct:6.2f}%)  {box}')
        print(f'          -> {os.path.relpath(p1, ROOT)}')
        print(f'          -> {os.path.relpath(p2, ROOT)}')
    print(f'共比较 {len(names)} 帧，改动像素合计 {total}')


def main():
    # chars.py 的自动眨眼用了 hash(kind)，它每个进程都不同；固定种子，before / after 两次运行才画出同一帧
    if os.environ.get('PYTHONHASHSEED') != '0':
        import subprocess
        env = dict(os.environ, PYTHONHASHSEED='0')
        sys.exit(subprocess.call([sys.executable, os.path.abspath(__file__)] + sys.argv[1:], env=env))
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--at', nargs='+', metavar='SEC', help='渲染这些时刻的单帧')
    ap.add_argument('--sheet', metavar='A-B:STEP', help='渲染 A 到 B 秒、每隔 STEP 秒一格的 3 列联系表')
    ap.add_argument('--tag', help='存到 out/preview/<tag>/，用于 before / after 对比')
    ap.add_argument('--compare', nargs='*', metavar='TAG', help='比较两个标签，默认 before after')
    ap.add_argument('--thr', type=int, default=2, help='像素差超过多少算改动（0–255，默认 2）')
    ap.add_argument('--dir', default=os.path.join(ROOT, 'out', 'preview'), help='输出目录，默认 out/preview')
    a = ap.parse_args()
    if not (a.at or a.sheet or a.compare is not None):
        ap.print_help()
        sys.exit(1)
    if a.compare is not None and len(a.compare) not in (0, 2):
        ap.error('--compare 后面要么不写，要么写两个标签')

    base = os.path.abspath(a.dir)
    d = os.path.join(base, a.tag) if a.tag else base
    times = parse_times(a.at) if a.at else []
    if times:
        do_at(times, d)
    if a.sheet:
        do_sheet(a.sheet, d)
    if a.compare is not None:
        ta, tb = a.compare or ('before', 'after')
        do_compare(base, ta, tb, times, a.thr)


if __name__ == '__main__':
    main()
