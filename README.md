# Silk Fragrance （丝绸香） — a code-animated music video

A music video drawn entirely with code. The film illustrates an original 36-line poem about Hangzhou and West Lake, written by the repository owner. No footage, no stock images: every frame is rendered by a Python program (`make_mv.py`, ~6,100 frames at 1920×824, 25 fps), then set to an original song.

**Watch:** [film.mp4](film.mp4) — the finished MV (4:08, web encode). The song on its own: [song.mp3](song.mp3). The poem: [poem.txt](poem.txt).

## Highlights

- **Silk-scroll opening** — the film begins as an unrolling silk scroll.
- **2.5D layered scenes** — parallax layers of the lake, temples, hills and legends, all drawn procedurally.
- **Hand-drawn map motif** — a stylised Hangzhou map threads the chapters together.
- **Signature ending** — the author's calligraphic signature (Great Vibes font, SIL Open Font License) signs the final frame.

## Files

| File | What it is |
| --- | --- |
| `make_mv.py` | The main render program — scenes, layers, particles, typography, timing to the song |
| `render_v3.py`, `render_fix.py` | Render drivers / fix-up passes used during production |
| `make_cover*.py` | Cover-art generators |
| `poem.txt` | The original poem (36 lines, Chinese) |
| `song.mp3` | The original song the film is cut to |
| `film.mp4` | The finished MV (web encode, 20 MB; master render 1920×824, 25 fps) |
| `cover_16x9.png`, `cover_scroll.png`, `cover_silk.png` | Cover art variants |
| `GreatVibes-Regular.ttf` | Signature font (© The Great Vibes Project Authors, SIL OFL 1.1) |

## Re-rendering

Requires Python 3 with Pillow and ffmpeg on PATH. The renderer draws frames into `frames/` and assembles them against `song.mp3`. It is a production script rather than a polished tool — expect long render times.

## License

Code and film © 2026 beihaiyouyu, released under the MIT License — see [LICENSE](LICENSE). The bundled font is under its own license (SIL Open Font License 1.1).
