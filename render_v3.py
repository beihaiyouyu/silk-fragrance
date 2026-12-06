import os, subprocess, sys
from multiprocessing import Process
import make_mv

BASE = os.path.dirname(os.path.abspath(__file__))
TOTAL = 6209

def worker(a, b, seg):
    make_mv.load_assets()
    out = os.path.join(BASE, f"seg_{seg}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x824", "-r", "25", "-i", "-", "-an", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(make_mv.render_frame(f / 25.0).tobytes())
        if f % 250 == 0:
            print(f"seg{seg} frame {f}", flush=True)
    p.stdin.close(); p.wait()
    print(f"seg{seg} done rc={p.returncode}", flush=True)

if __name__ == "__main__":
    bounds = [(0, 2070), (2070, 4140), (4140, TOTAL)]
    procs = [Process(target=worker, args=(a, b, i)) for i, (a, b) in enumerate(bounds)]
    for p in procs: p.start()
    for p in procs: p.join()
    print("ALL_SEGMENTS_DONE", flush=True)
