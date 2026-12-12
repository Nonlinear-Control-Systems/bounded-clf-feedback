"""Check every decoded frame and its timestamp in the five distributed films."""
from pathlib import Path
import av
from render import FILMS

def verify(root):
    for name, (duration, _) in FILMS.items():
        with av.open(str(root / (name + ".mp4"))) as video:
            stream = video.streams.video[0]
            if stream.codec_context.name != "h264" or stream.average_rate != 30:
                raise ValueError(f"Unexpected format for {name}")
            n = 0
            for frame in video.decode(stream):
                if frame.is_corrupt or (frame.width, frame.height) != (1920, 1080):
                    raise ValueError(f"Corrupt or incorrectly sized frame {name} {n}")
                if frame.pts * frame.time_base * 30 != n:
                    raise ValueError(f"Invalid timestamp in {name} frame {n}")
                n += 1
            if n != duration * 30:
                raise ValueError(f"Missing frames in {name}")
            print(f"{name}  {n} frames  {duration} s  OK")

if __name__ == "__main__":
    verify(Path(__file__).resolve().parent.parent / "docs" / "media")
