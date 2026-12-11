"""Generate an INTERNAL still contact sheet for reviewing a history documentary.
It creates a proof sheet only; never burns text into actual video.
Run inside the project folder AFTER history_render.py shots.
"""
import argparse
import csv
import io
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--beats", default="BEATS.tsv")
    p.add_argument("--output", default="history/QC_contact_sheet.jpg")
    p.add_argument("--columns", type=int, default=4)
    a = p.parse_args()
    with open(a.beats, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    w, h, label_h, pad = 320, 180, 32, 12
    cols = max(1, a.columns)
    sheet = Image.new("RGB", (cols * (w + pad) + pad, ((len(rows)+cols-1)//cols) * (h+label_h+pad) + pad), "#f4f1e9")
    draw = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        clip = Path("history/shots") / (r["id"] + ".mp4")
        if not clip.is_file():
            raise FileNotFoundError(f"Missing shot {clip}")
        sec = (float(r["end"]) - float(r["start"])) / 2
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(sec), "-i", str(clip), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "mjpeg", "-"]
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode:
            raise RuntimeError(f"Cannot preview {clip}: {res.stderr.decode(errors='replace')}")
        with Image.open(io.BytesIO(res.stdout)) as im:
            thumb = im.convert("RGB").resize((w,h), Image.Resampling.LANCZOS)
        x, y = pad + (i%cols)*(w+pad), pad+(i//cols)*(h+label_h+pad)
        sheet.paste(thumb, (x,y))
        # Timecode labels ONLY on the external review sheet, not in MP4.
        draw.text((x+5,y+h+6), f"Scene {r['id']} | {float(r['start']):.1f}-{float(r['end']):.1f}s", fill="#222222")
    out = Path(a.output); out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=86)
    print(f"Review this external contact sheet (not a frame of the final video): {out.resolve()}")

if __name__ == "__main__":
    main()
