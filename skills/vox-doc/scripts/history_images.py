"""Generate full-frame, cinematic historical images for BEATS.tsv via an installed Flow Connector.

Run from the project folder. Does not cut out backgrounds or add lettering.
    python path/to/history_images.py --check
    python path/to/history_images.py
    python path/to/history_images.py --new-project

Requires Flow Connector to be working, as verified by flow-auto doctor --site flow.
AI image generators can still introduce text into the image: visually QC every result.
"""
import argparse
import csv
import glob
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

FLOW = shutil.which("flow-auto") or "flow-auto"
NEGATIVE = (
    "Feature-film-grade photorealistic historical reconstruction, cinematic natural lighting, "
    "period-accurate buildings, props and clothing, rich environmental depth, historically grounded "
    "material textures, convincing human anatomy, subtle film grain, visual storytelling, "
    "frame composed to animate with a gentle push-in or pan, 16:9 widescreen. "
    "NO written or readable content of any kind: no text, letters, numbers, symbols that resemble writing, "
    "captions, subtitles, titles, logos, branding, watermark, date stamps, signs, labels, "
    "lower-thirds, borders, UI, infographic, diagram, modern objects, modern clothes, cartoon, vector art, "
    "flat cut-outs or Vox-style graphics. If a document or inscription is present, its marks must be "
    "unreadable and not the focal point. Keep people, geography, clothing and architecture consistent "
    "with the specified era and place."
)


def beats():
    with open("BEATS.tsv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if not rows or not {"id", "image", "image_prompt"}.issubset(rows[0]):
        raise ValueError("Missing or malformed BEATS.tsv")
    return rows


def prompt(r):
    p = r["image_prompt"].strip()
    if not p:
        raise ValueError(f"BEATS.tsv row {r['id']} has no image_prompt. Visual prompts must be curated, not invented.")
    return (p + ". Historical era: " + (r.get("era") or "unspecified") + ". Place: " +
            (r.get("location") or "unspecified") + ". " + NEGATIVE)


def downloads():
    if os.environ.get("FLOW_DOWNLOADS"):
        return [os.path.expanduser(os.environ["FLOW_DOWNLOADS"])]
    root = os.path.expanduser("~/Downloads")
    return [root] + glob.glob(os.path.join(root, "*/"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Validate prompts and report existing images; no Flow calls")
    ap.add_argument("--new-project", action="store_true")
    ap.add_argument("--wait-seconds", type=int, default=2700)
    a = ap.parse_args()
    rows = beats()
    pending = []
    for r in rows:
        image = Path(r["image"])
        if image.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            raise ValueError(f"Invalid image path for {r['id']}: {image}")
        if r.get("video") and Path(r["video"]).is_file():
            continue  # pre-animated historical reconstruction replaces a still
        if not image.is_file():
            prompt(r)
            pending.append(r)
    print(f"BEATS.tsv has {len(rows)} scenes, {len(rows)-len(pending)} images present, {len(pending)} missing")
    if a.check or not pending:
        return
    if not shutil.which("flow-auto"):
        raise RuntimeError("flow-auto not found. Install Flow Connector using its extension's own setup prompt; no URL or API key guessed.")
    folder = re.sub(r"[^a-z0-9_-]", "_", Path.cwd().name.lower()) + "_history"
    pace = (os.getenv("FLOW_PACE") or "--batch 4 --delay 8-12").split()
    # Avoid silently consuming a stale asset from an earlier Flow generation.
    submitted_since = time.time()
    before = set()
    for root in downloads():
        before.update(str(f) for f in Path(root, folder).glob("*"))
    for i, r in enumerate(pending):
        # This CLI syntax is inherited from the bundled elements.py. Confirm against installed flow-auto --help.
        cmd = [FLOW, "generate", "create", "flow-text-to-image", "--prompt", prompt(r),
               "--model", "nano-banana-2", "--aspect-ratio", "16:9", "--outputs", "1",
               "--index", str(int(r["id"])), "--folder", folder] + pace
        if a.new_project and i == 0:
            cmd.append("--new-project")
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(f"Flow submission for scene {r['id']} failed:\n{p.stderr or p.stdout}")
        print(f"scene {r['id']} submitted")
    finish = time.monotonic() + a.wait_seconds
    while time.monotonic() < finish:
        ls = subprocess.run([FLOW, "generate", "list"], capture_output=True, text=True)
        busy = re.findall(r"(?m)^\S{8}\S*\s+(?:queued|running|downloading)\b", ls.stdout)
        if not busy:
            break
        time.sleep(15)
    missing = []
    for r in pending:
        hits = []
        for root in downloads():
            base = Path(root, folder)
            hits.extend(f for f in base.glob("*") if re.match(rf"0*{int(r['id'])} - ", f.name)
                        and (str(f) not in before or f.stat().st_mtime >= submitted_since - 4))
        if not hits:
            missing.append(r["id"]); continue
        hit = max(hits, key=lambda p: p.stat().st_mtime)
        dest = Path(r["image"]); dest.parent.mkdir(parents=True, exist_ok=True)
        if hit.suffix.lower() != dest.suffix.lower():
            # Safely convert to the planned format rather than storing e.g. JPEG bytes under .png.
            from PIL import Image
            with Image.open(hit) as im:
                im.convert("RGB").save(dest)
        else:
            shutil.copy2(hit, dest)
        print(f"scene {r['id']} -> {dest}")
    if missing:
        raise RuntimeError(f"Fresh Flow outputs not found for scenes {', '.join(missing)}; check Flow Downloads and --folder, then retry. Stale old files are intentionally ignored.")
    # Fail loudly if the provider returned the exact same image for different rows.
    import hashlib
    digest_map = {}
    for r in rows:
        path = Path(r["image"])
        if path.is_file():
            h = hashlib.sha256(path.read_bytes()).hexdigest()
            digest_map.setdefault(h, []).append(r["id"])
    duplicates = [v for v in digest_map.values() if len(v) > 1]
    if duplicates:
        raise RuntimeError(f"Duplicate image bytes across scenes {duplicates}. Regenerate affected shots; do not use mismatched/repeated footage.")
    print("All images saved. QC for invented details, anatomy, repeated frames and accidental lettering BEFORE rendering.")

if __name__ == "__main__":
    main()
