#!/usr/bin/env python3
"""Render a `script --log-out OUT --log-timing TIMING` recording to an MP4.

A small terminal emulator (text, newlines, carriage returns, colours, clear screen)
replays the output with its recorded timing; pauses longer than --max-idle are
shortened, so waits for the model don't fill the video. Needs Pillow and ffmpeg.

  python3 media/render.py OUT TIMING demo.mp4 [--cols 110 --rows 32 --max-idle 1.2]
"""
import argparse
import codecs
import os
import re
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
BG, FG, DIM = (24, 26, 33), (220, 223, 228), (130, 136, 150)
PALETTE = {30: (60, 63, 72), 31: (235, 100, 100), 32: (120, 210, 120), 33: (240, 200, 90),
           34: (110, 160, 240), 35: (200, 130, 220), 36: (100, 210, 220), 37: (220, 223, 228)}


class Term:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.clear()
        self.fg, self.bold, self.dim = FG, False, False
        self.decoder = codecs.getincrementaldecoder("utf-8")("replace")
        self.pending = ""

    def clear(self):
        self.grid = [[(" ", FG, False) for _ in range(self.cols)] for _ in range(self.rows)]
        self.x = self.y = 0

    def newline(self):
        self.x = 0
        self.y += 1
        if self.y >= self.rows:
            self.grid.pop(0)
            self.grid.append([(" ", FG, False) for _ in range(self.cols)])
            self.y = self.rows - 1

    def sgr(self, params):
        for p in [int(v) if v else 0 for v in params.split(";")] or [0]:
            if p == 0:
                self.fg, self.bold, self.dim = FG, False, False
            elif p == 1:
                self.bold = True
            elif p == 2:
                self.dim = True
            elif p in PALETTE:
                self.fg = PALETTE[p]
            elif 90 <= p <= 97:
                self.fg = PALETTE[p - 60]
            elif p == 39:
                self.fg = FG

    def feed(self, data):
        text = self.pending + self.decoder.decode(data)
        self.pending = ""
        i = 0
        while i < len(text):
            c = text[i]
            if c == "\x1b":
                m = re.match(r"\x1b\[([0-9;?]*)([A-Za-z])", text[i:])
                if m:
                    if m.group(2) == "m":
                        self.sgr(m.group(1))
                    elif m.group(2) == "J" and m.group(1) in ("2", "3"):
                        self.clear()
                    elif m.group(2) == "H":
                        self.x = self.y = 0
                    i += m.end()
                    continue
                m = re.match(r"\x1b\][^\x07]*(\x07|\x1b\\)", text[i:])
                if m:
                    i += m.end()
                    continue
                if len(text) - i < 16:  # escape split across chunks
                    self.pending = text[i:]
                    return
                i += 1
                continue
            if c == "\n":
                self.newline()
            elif c == "\r":
                self.x = 0
            elif c == "\b":
                self.x = max(0, self.x - 1)
            elif c == "\t":
                self.x = min(self.cols - 1, (self.x // 8 + 1) * 8)
            elif c >= " ":
                if self.x >= self.cols:
                    self.newline()
                colour = DIM if self.dim and self.fg == FG else self.fg
                self.grid[self.y][self.x] = (c, colour, self.bold)
                self.x += 1
            i += 1


def draw(term, font, bold, cw, ch, size, pad):
    img = Image.new("RGB", size, BG)
    d = ImageDraw.Draw(img)
    for r, row in enumerate(term.grid):
        for c, (glyph, colour, b) in enumerate(row):
            if glyph != " ":
                d.text((pad[0] + c * cw, pad[1] + r * ch), glyph, fill=colour, font=bold if b else font)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"), ap.add_argument("timing"), ap.add_argument("mp4")
    ap.add_argument("--cols", type=int, default=110)
    ap.add_argument("--rows", type=int, default=32)
    ap.add_argument("--max-idle", type=float, default=1.2)
    ap.add_argument("--font-size", type=int, default=26)
    a = ap.parse_args()

    font, bold = ImageFont.truetype(FONT, a.font_size), ImageFont.truetype(FONT_BOLD, a.font_size)
    cw = round(font.getlength("M"))
    ch = round(a.font_size * 1.2)
    size = (1920, 1080)
    pad = ((size[0] - cw * a.cols) // 2, (size[1] - ch * a.rows) // 2)

    raw = open(a.out, "rb").read()
    pos = raw.index(b"\n") + 1 if raw.startswith(b"Script started") else 0
    events = []
    for line in open(a.timing):
        parts = line.split()
        if len(parts) == 3 and parts[0] == "O":   # advanced format: O <delay> <bytes>
            parts = parts[1:]
        elif len(parts) != 2:                      # input, header or signal entries
            continue
        n = int(parts[1])
        events.append((float(parts[0]), raw[pos:pos + n]))
        pos += n

    term, tmp = Term(a.cols, a.rows), tempfile.mkdtemp()
    frames, pending, frame_no = [], 0.0, 0
    min_frame = 1 / 30
    for n, (delay, data) in enumerate(events):
        if n == 0:
            delay = 0.0  # the setup before the first output is not part of the show
        pending += min(delay, a.max_idle)
        if pending >= min_frame or not frames:
            path = os.path.join(tmp, f"{frame_no:06d}.png")
            draw(term, font, bold, cw, ch, size, pad).save(path)
            frames.append((path, max(pending, min_frame)))
            frame_no += 1
            pending = 0.0
        term.feed(data)
    path = os.path.join(tmp, f"{frame_no:06d}.png")
    draw(term, font, bold, cw, ch, size, pad).save(path)
    frames.append((path, 3.0))

    concat = os.path.join(tmp, "list.txt")
    with open(concat, "w") as f:
        for p, dur in frames:
            f.write(f"file '{p}'\nduration {dur:.3f}\n")
        f.write(f"file '{frames[-1][0]}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", concat,
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-movflags", "+faststart", a.mp4], check=True)
    shutil.rmtree(tmp)
    total = sum(d for _, d in frames)
    print(f"{a.mp4}: {len(frames)} frames, {total:.1f} s")


if __name__ == "__main__":
    main()
