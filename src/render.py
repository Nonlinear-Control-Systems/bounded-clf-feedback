"""Render an MP4 or inspect a still frame. Run with --help for all options."""
import argparse
import importlib
import os
from pathlib import Path
import subprocess
import tempfile

import imageio_ffmpeg
from PIL import Image
import skia as sk

import dynamics

# Duration and poster time, in seconds of playback.
FILMS = {"pendulum": (31, 9.25), "hpa": (30, 19.6), "circle": (27, 9.2),
         "scalar": (23, 10.), "corners": (18, 5.2)}


def frame(surface, scene, data, sec, width):
    c = surface.getCanvas()
    c.save()
    c.scale(width/1920, width/1920)
    scene(c, data, sec)
    c.restore()
    return surface.makeImageSnapshot()


def poster(img, file):
    a = img.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    Image.fromarray(a).convert("RGB").save(file, "PNG", optimize=True)


def render(name, args):
    scene = importlib.import_module(name).film
    d = dynamics.load(name, args.cache)
    duration, cover = FILMS[name]
    w = args.width
    h = w*9//16
    target = args.out
    target.mkdir(exist_ok=True, parents=True)
    surface = sk.Surface(w, h)
    if args.still is not None:
        if not 0 <= args.still <= duration:
            raise ValueError("Frame outside the film")
        poster(frame(surface, scene, d, args.still, w), target/f"{name}-{args.still:g}.png")
        return
    poster(frame(surface, scene, d, cover, w), target/f"{name}.png")
    n = args.fps*duration
    fmt = "bgra" if surface.imageInfo().colorType()==sk.ColorType.kBGRA_8888_ColorType else "rgba"
    with tempfile.TemporaryDirectory(dir=target) as temp:
        dest = Path(temp)/(name+".mp4")
        command = [imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-nostdin", "-y",
                   "-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{w}x{h}", "-r", str(args.fps),
                   "-i", "-", "-an", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                   "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
                   "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
                   "-threads", str(args.threads), "-movflags", "+faststart", str(dest)]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as pipe:
            try:
                for j in range(n):
                    snap = frame(surface, scene, d, j/args.fps, w)
                    pipe.stdin.write(snap.tobytes())
                    if j % (args.fps*5) == 0:
                        print(f"{name}  {j}/{n}", flush=True)
            finally:
                pipe.stdin.close()
            if pipe.wait():
                raise RuntimeError(f"FFmpeg failed for {name}")
        os.replace(dest, target/dest.name)
    print(f"{name}  {n}/{n}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=(*FILMS, "all", "check"), nargs="?", default="all")
    parser.add_argument("--out", type=Path, default=dynamics.HERE.parent/"docs"/"media")
    parser.add_argument("--data", type=Path, default=dynamics.HERE.parent/"docs"/"data")
    parser.add_argument("--cache", type=Path, default=None, help="Optional cache for numerical arrays")
    parser.add_argument("--fps", type=int, default=30, choices=(24, 30, 60))
    parser.add_argument("--width", type=int, default=1920, choices=(960, 1280, 1920, 2560, 3840))
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--still", type=float, help="Render a single frame at this playback time")
    a = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        if a.cache is None:
            a.cache = Path(tmp)
        if a.scene in ("all","check"):
            dynamics.validate(a.data, a.cache)
            if a.scene == "check":
                return
        for name in FILMS if a.scene=="all" else (a.scene,):
            render(name, a)


if __name__=="__main__":
    main()
