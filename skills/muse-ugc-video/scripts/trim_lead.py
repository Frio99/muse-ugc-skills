#!/Users/fuigui/miniconda3/bin/python3
# -*- coding: utf-8 -*-
"""掐掉 Muse 视频开头的首帧定格期。

Muse 产出视频的首帧总是带着图片：开头约 0.5~0.6 秒画面就是输入图本身（人物不动、
机位不动），拼接时每段开头都会露馅。本脚本用帧间差分能量曲线找出画面真正开始运动
（或开始有微动）的时刻，从那里起剪；尾段 3.5 秒后模型易乱动，默认一并裁掉。

用法:
  python3 trim_lead.py clips/                 # 就地掐头，输出 <段号>_trim.mp4
  python3 trim_lead.py clips/ -o trimmed/     # 输出到别的目录
  python3 trim_lead.py A01.mp4 --tail 3.2     # 单文件，并指定尾段裁剪线（秒）

依赖: ffmpeg、Pillow（review_sheet.py 已有）。
"""
import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image
import io
import numpy as np


def frame_diffs(path, fps=4):
    """每 1/fps 秒一帧，返回相邻帧绝对差均值列表（能量曲线）。"""
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale=192:-1",
         "-f", "image2pipe", "-vcodec", "png", "-"],
        capture_output=True)
    data, frames, pos = proc.stdout, [], 0
    while pos < len(data):
        end = data.find(b"IEND", pos)
        if end == -1:
            break
        end += 8
        try:
            frames.append(np.array(Image.open(io.BytesIO(data[pos:end])).convert("L")).astype(float))
        except Exception:
            pass
        pos = end
    if len(frames) < 4:
        raise SystemExit(f"抽帧失败或帧太少: {path}")
    return [float(np.abs(frames[i + 1] - frames[i]).mean()) for i in range(len(frames) - 1)]


def find_motion_start(diffs, fps=4):
    """首帧定格期的能量接近 0；运动/微动期能量抬升并保持。取能量超过
    静止基线 3 倍且连续 2 拍成立的第一个时刻。"""
    baseline = min(diffs[:4]) if len(diffs) >= 4 else min(diffs)
    thr = max(baseline * 3.0, 0.6)
    for i in range(len(diffs) - 1):
        if diffs[i] > thr and diffs[i + 1] > thr:
            return (i + 1) / fps
    return 0.5  # 兜底：没探到明显抬升就按经验值掐 0.5s


def trim(src, start, tail, out):
    dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(src)],
        capture_output=True, text=True).stdout.strip() or 0)
    keep = max(dur - start - tail, 0.5)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.2f}", "-i", str(src),
         "-t", f"{keep:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(out)],
        check=True)
    print(f"{src.name}: 首帧定格期 {start:.2f}s，尾裁 {tail:.1f}s，保留 {keep:.2f}s -> {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("inputs", nargs="+", help="视频文件或目录（目录则处理其中全部 .mp4）")
    ap.add_argument("-o", "--outdir", default=None, help="输出目录（默认与源文件同目录，加 _trim 后缀）")
    ap.add_argument("--tail", type=float, default=2.5,
                    help="尾段裁掉秒数（默认 2.5：6 秒素材取中段，避开尾段乱动）")
    ap.add_argument("--fps", type=float, default=4, help="能量曲线采样帧率（默认 4）")
    args = ap.parse_args()

    files = []
    for p in map(Path, args.inputs):
        if p.is_dir():
            files += sorted(p.glob("*.mp4"))
        else:
            files.append(p)
    if not files:
        raise SystemExit("没找到 .mp4 文件")

    outdir = Path(args.outdir) if args.outdir else None
    for f in files:
        start = find_motion_start(frame_diffs(f, args.fps), args.fps)
        dest_dir = outdir or f.parent
        dest_dir.mkdir(parents=True, exist_ok=True)
        name = f"{f.stem}_trim.mp4"
        trim(f, start, args.tail, dest_dir / name)


if __name__ == "__main__":
    main()
