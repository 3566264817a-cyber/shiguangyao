"""一条命令重画《拾光谣》：多进程逐帧渲染，再拼接成片。

python render.py                         # 无声完整版 -> out/shiguangyao.mp4
python render.py --audio song.mp3        # 配上你自己的音轨
python render.py --start 218 --end 230   # 只画其中一段（秒）
"""
import argparse, os, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
FPS, NF = 30, 7465


def find_ffmpeg():
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--start', type=float, default=0)
    ap.add_argument('--end', type=float, default=NF / FPS)
    ap.add_argument('--workers', type=int, default=max(1, min(8, (os.cpu_count() or 4) // 2)))
    ap.add_argument('--audio', help='可选音轨；只在渲染完整版时与画面对齐')
    ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'shiguangyao.mp4'))
    a = ap.parse_args()

    ff, t0 = find_ffmpeg(), time.time()
    f0, f1 = max(0, round(a.start * FPS)), min(NF, round(a.end * FPS))
    if f1 <= f0:
        ap.error('--end 必须大于 --start')
    out = os.path.abspath(a.out)
    tmp = out + '.parts'
    os.makedirs(tmp, exist_ok=True)

    n = min(a.workers, f1 - f0)
    cuts = [f0 + (f1 - f0) * k // n for k in range(n + 1)]
    parts = [os.path.join(tmp, f'{k:02d}.mp4') for k in range(n)]
    procs = [subprocess.Popen([sys.executable, os.path.join(ROOT, 'anim', 'mv.py'), 'video', str(cuts[k]), str(cuts[k + 1]), parts[k]],
                              stdout=subprocess.DEVNULL) for k in range(n)]
    if any([p.wait() for p in procs]):
        sys.exit('渲染失败，请看上面的报错')

    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    cmd = [ff, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst]
    if a.audio:
        cmd += ['-ss', str(f0 / FPS), '-i', a.audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest', '-map_metadata', '-1']
    subprocess.run(cmd + ['-c:v', 'copy', '-movflags', '+faststart', out], check=True)
    shutil.rmtree(tmp)
    print(f'{f1 - f0} 帧，用时 {time.time() - t0:.0f} 秒 -> {out}')


if __name__ == '__main__':
    main()
