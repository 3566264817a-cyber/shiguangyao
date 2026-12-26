"""校验逐字时间轴 lyrics_timed.json，并可按句（或按字）平移时间做手工微调。

    python tools/check_timing.py data/lyrics_timed.json
    python tools/check_timing.py data/lyrics_timed.json --skip 21 38
    python tools/check_timing.py data/lyrics_timed.json --shift 0:6 -1.3
    python tools/check_timing.py data/lyrics_timed.json --shift 5 0.15 --out data/lyrics_timed.json

句号从 0 开始，与 anim/mv.py 里 load_lines() 的 i 一致。
--shift 默认把结果写到 out/<原文件名>.shifted.json，不会改动原文件；
确认无误后再用 --out 显式指定要覆盖的路径。

退出码：0 = 没有错误（可以有警告），1 = 有错误，2 = 文件读不进来。
只用 Python 标准库。
"""
import argparse, difflib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAP = 1.5       # 句内相邻两字开口间隔超过这么多秒，提示核对（拖长音也会触发）
SHORT = 0.5     # 整句短于这么多秒，提示可能是对齐工具的碎片
EDGE = 0.05     # 字的时刻允许越出句子起止的容差
STRIP = ' \u3000()（）'


def norm(s):
    return ''.join(ch for ch in s if ch not in STRIP)


def fmt(x):
    return f'{x:.3f}s'


def read_lyrics_txt(path):
    """返回 [(歌词, 段落名)]；跳过空行与 [段落] 标记行。"""
    out, sec = [], ''
    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            s = raw.strip()
            if not s:
                continue
            m = re.fullmatch(r'\[(.*)\]', s)
            if m:
                sec = m.group(1).strip()
                continue
            out.append((s, sec))
    return out


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, where, msg):
        self.items.append((level, where, msg))

    def count(self, level):
        return sum(1 for lv, _, _ in self.items if lv == level)


def check(data, lyrics=None, skip=()):
    rep = Report()
    if not isinstance(data, list) or not data:
        rep.add('错误', '文件', '顶层必须是非空数组：[{text, start, end, chars:[{c, s, e}]}, ...]')
        return rep, None
    skip = set(skip)
    idx = [i for i in range(len(data)) if i not in skip]

    # ---- 结构与句内
    ok, multi = [], []
    for i in idx:
        L, w = data[i], f'#{i}'
        if not isinstance(L, dict) or not all(k in L for k in ('text', 'start', 'end', 'chars')):
            rep.add('错误', w, '缺少字段，需要 text / start / end / chars')
            continue
        try:
            st, en = float(L['start']), float(L['end'])
            chs = [(str(u['c']), float(u['s']), float(u['e'])) for u in L['chars']]
        except (KeyError, TypeError, ValueError):
            rep.add('错误', w, 'start / end / chars[].s / chars[].e 必须是数字，chars[].c 必须是字符串')
            continue
        txt = norm(L['text'])
        if not txt:
            rep.add('错误', w, '空文本：text 去掉空格和括号后什么都不剩')
        if not chs:
            rep.add('错误', w, f'「{L["text"]}」没有任何逐字条目 chars')
            continue
        ok.append(i)
        if en < st:
            rep.add('错误', w, f'end {fmt(en)} 早于 start {fmt(st)}')
        if en - st < SHORT:
            rep.add('警告', w, f'「{L["text"]}」整句只有 {en - st:.3f}s，像是对齐工具切出的碎片')
        joined = norm(''.join(c for c, _, _ in chs))
        if txt and joined != txt:
            rep.add('警告', w, f'逐字拼起来是「{joined}」，和 text「{txt}」不一致')
        multi += [(i, c.strip()) for c, _, _ in chs if len(norm(c)) > 1]
        for k, (c, s, e) in enumerate(chs):
            if not norm(c):
                rep.add('警告', w, f'第 {k} 个条目是空字符，渲染时会被跳过')
            if e < s:
                rep.add('错误', w, f'「{c.strip()}」e {fmt(e)} 早于 s {fmt(s)}')
            if s < st - EDGE or s > en + EDGE:
                rep.add('警告', w, f'「{c.strip()}」开口 {fmt(s)} 落在整句 {fmt(st)}–{fmt(en)} 之外')
        for k in range(1, len(chs)):
            (c0, s0, _), (c1, s1, _) = chs[k - 1], chs[k]
            if s1 < s0:
                rep.add('错误', w, f'逐字时间倒退：「{c0.strip()}」{fmt(s0)} 之后的「{c1.strip()}」是 {fmt(s1)}')
            elif s1 - s0 > GAP:
                rep.add('提示', w, f'「{c0.strip()}」→「{c1.strip()}」相隔 {s1 - s0:.3f}s（{fmt(s0)} → {fmt(s1)}）：是拖长音，还是「{c1.strip()}」对错了位置')

    if multi:
        eg = '、'.join(f'#{i}「{c}」' for i, c in multi[:3])
        rep.add('提示', '逐字', f'{len(multi)} 个条目一次含多个字（如 {eg}），渲染时在条目时长内均分，想更准可手工拆开')

    # ---- 句与句之间
    for a, b in zip(ok, ok[1:]):
        A, B = data[a], data[b]
        if B['start'] < A['start']:
            rep.add('错误', f'#{a}→#{b}', f'句首时间倒退：{fmt(A["start"])} → {fmt(B["start"])}')
            continue
        last, first = A['chars'][-1], B['chars'][0]
        if first['s'] <= last['s']:
            rep.add('错误', f'#{a}→#{b}',
                    f'#{a} 末字「{last["c"].strip()}」{fmt(last["s"])} 与 #{b} 首字「{first["c"].strip()}」{fmt(first["s"])} 同时或倒序开口'
                    + (f'，整句重叠 {A["end"] - B["start"]:.3f}s' if A['end'] > B['start'] else ''))
        elif A['end'] > B['start']:
            rep.add('警告', f'#{a}→#{b}', f'句尾与下一句重叠 {A["end"] - B["start"]:.3f}s（#{a} end {fmt(A["end"])} > #{b} start {fmt(B["start"])}）')
        if norm(A['text']) == norm(B['text']):
            rep.add('提示', f'#{a}→#{b}', f'相邻两句文字相同「{A["text"]}」：确认是演唱重复，还是对齐工具重复切出')

    # ---- 与 lyrics.txt 对照
    align = None
    if lyrics is not None:
        lt = [norm(s) for s, _ in lyrics]
        jt = [norm(data[i]['text']) for i in ok]
        sm = difflib.SequenceMatcher(None, lt, jt, autojunk=False)
        extra, missing, secs = [], [], []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                for k in range(i2 - i1):
                    sec_txt, sec_json = lyrics[i1 + k][1], data[ok[j1 + k]].get('section', '')
                    if sec_txt and sec_json and sec_txt != sec_json:
                        secs.append((ok[j1 + k], sec_json, sec_txt))
            if tag in ('replace', 'insert'):
                extra += [ok[j] for j in range(j1, j2)]
            if tag in ('replace', 'delete'):
                missing += list(range(i1, i2))
        for j in extra:
            rep.add('提示', f'#{j}', f'「{data[j]["text"]}」在 lyrics.txt 里没有对应的一行（重复演唱或对齐碎片）')
        for k in missing:
            rep.add('警告', 'lyrics.txt', f'第 {k + 1} 句歌词「{lyrics[k][0]}」在时间轴里找不到')
        if secs:
            rep.add('提示', 'section', f'{len(secs)} 句的 section 和 lyrics.txt 的段落标记不同，例如 #{secs[0][0]}：'
                    f'JSON 写「{secs[0][1]}」，lyrics.txt 是「{secs[0][2]}」（渲染不读 section，仅供核对）')
        align = (len(lyrics), len(ok), len(ok) - len(extra), len(missing))
    return rep, align


def summarize(path, data, rep, align, skip):
    n_chars = sum(len(norm(u['c'])) for L in data for u in L.get('chars', []) if isinstance(u, dict) and 'c' in u)
    print(f'文件：{os.path.relpath(path)}')
    print(f'句数：{len(data)}' + (f'（--skip 跳过 {" ".join("#" + str(i) for i in sorted(skip))}，参与检查 {len(data) - len(skip)}）' if skip else ''))
    try:
        t0, t1 = min(L['start'] for L in data), max(L['end'] for L in data)
        durs = [L['end'] - L['start'] for L in data]
        print(f'字数：{n_chars}　时间跨度：{fmt(t0)} – {fmt(t1)}　平均每句 {sum(durs) / len(durs):.2f}s')
    except (KeyError, TypeError, ValueError):
        pass
    if align:
        nt, nj, matched, missing = align
        print(f'lyrics.txt：{nt} 句歌词，时间轴 {nj} 句，按文字顺序对上 {matched} 句，缺 {missing} 句')
    print()
    order = {'错误': 0, '警告': 1, '提示': 2}
    for lv, w, msg in sorted(rep.items, key=lambda x: order[x[0]]):
        print(f'[{lv}] {w:<9} {msg}')
    if not rep.items:
        print('没有发现问题。')
    print(f'\n合计：错误 {rep.count("错误")}，警告 {rep.count("警告")}，提示 {rep.count("提示")}')


def shift(data, spec, sec):
    m = re.fullmatch(r'(\d+)(?::(\d+))?', spec)
    if not m:
        sys.exit(f'--shift 的句号写成 N 或 N:K（第 N 句第 K 个条目），收到「{spec}」')
    i = int(m.group(1))
    if i >= len(data):
        sys.exit(f'没有第 {i} 句（共 {len(data)} 句，从 0 开始数）')
    L = data[i]
    r3 = lambda x: round(x + sec, 3)
    if m.group(2) is None:
        L['start'], L['end'] = r3(L['start']), r3(L['end'])
        for u in L['chars']:
            u['s'], u['e'] = r3(u['s']), r3(u['e'])
        return f'#{i}「{L["text"]}」整句平移 {sec:+.3f}s → {fmt(L["start"])} – {fmt(L["end"])}'
    k = int(m.group(2))
    if k >= len(L['chars']):
        sys.exit(f'#{i} 只有 {len(L["chars"])} 个条目（从 0 开始数）')
    u = L['chars'][k]
    u['s'], u['e'] = r3(u['s']), r3(u['e'])
    L['start'] = min(L['start'], min(v['s'] for v in L['chars'])) if k else u['s']
    L['end'] = max(L['end'], max(v['e'] for v in L['chars']))
    return f'#{i} 第 {k} 个条目「{u["c"].strip()}」平移 {sec:+.3f}s → {fmt(u["s"])} – {fmt(u["e"])}'


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('json', nargs='?', default=os.path.join(ROOT, 'data', 'lyrics_timed.json'), help='逐字时间轴，默认 data/lyrics_timed.json')
    ap.add_argument('--lyrics', help='用来对照句数的歌词文本，默认取同目录的 lyrics.txt；写 none 关闭')
    ap.add_argument('--skip', nargs='+', type=int, default=[], metavar='N', help='检查时跳过这些句号（模拟 anim/mv.py 跳过的句子）')
    ap.add_argument('--shift', nargs=2, action='append', metavar=('N[:K]', 'SEC'),
                    help='把第 N 句（或第 N 句第 K 个条目）平移 SEC 秒，可重复多次')
    ap.add_argument('--out', help='--shift 的输出路径，默认 out/<原文件名>.shifted.json')
    a = ap.parse_args()
    src = a.json

    try:
        with open(a.json, encoding='utf-8') as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        print(f'读不进 {a.json}：{e}')
        sys.exit(2)

    if a.shift:
        for spec, sec in a.shift:
            try:
                sec = float(sec)
            except ValueError:
                sys.exit(f'--shift 的秒数必须是数字，收到「{sec}」')
            print(shift(data, spec, sec))
        out = a.out or os.path.join(ROOT, 'out', os.path.splitext(os.path.basename(a.json))[0] + '.shifted.json')
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        print(f'已写入 {os.path.relpath(out)}，下面是平移后的检查结果\n')
        a.json = out

    lp = a.lyrics or os.path.join(os.path.dirname(os.path.abspath(src)), 'lyrics.txt')
    lyrics = None
    if a.lyrics != 'none' and os.path.exists(lp):
        lyrics = read_lyrics_txt(lp)
    elif a.lyrics and a.lyrics != 'none':
        sys.exit(f'找不到 {lp}')

    rep, align = check(data, lyrics, a.skip)
    summarize(a.json, data, rep, align, set(a.skip))
    sys.exit(1 if rep.count('错误') else 0)


if __name__ == '__main__':
    main()
