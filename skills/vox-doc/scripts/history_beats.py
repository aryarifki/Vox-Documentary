"""Create a voice-locked, no-text, ~4-5 second historical documentary shot plan.

Usage (from a project containing WORDS.tsv + VO.wav or mix.wav):
    python path/to/history_beats.py
    python path/to/history_beats.py --force

Edit `image_prompt`, `era`, `location`, and `source` before image generation.
This does NOT hallucinate historical details from the transcript.
"""
import argparse
import csv
import os
import subprocess
from pathlib import Path

MOTIONS = ("push_in", "pan_left", "push_in", "pan_right", "pull_out", "drift", "rise")
HEADERS = ["id", "start", "end", "voice_excerpt", "image_prompt", "image", "video", "motion", "era", "location", "source", "notes"]


def duration_of(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)], capture_output=True, text=True)
    if p.returncode or not p.stdout.strip():
        raise RuntimeError(f"ffprobe could not read audio duration: {path}\n{p.stderr}")
    return float(p.stdout.strip())


def read_words(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rs = list(csv.DictReader(f, delimiter="\t"))
    if not rs or not {"line", "start", "end", "word"}.issubset(rs[0]):
        raise ValueError("WORDS.tsv must contain: line, start, end, word. Run align.py first.")
    words = []
    for r in rs:
        w = dict(line=r["line"], start=float(r["start"]), end=float(r["end"]), word=r["word"])
        if w["start"] < 0 or w["end"] < w["start"]:
            raise ValueError(f"Bad word timing: {r}")
        words.append(w)
    if any(a["start"] > b["start"] for a, b in zip(words, words[1:])):
        raise ValueError("WORDS.tsv is not sorted by start time")
    return words


def break_at(words, first, shot_start, target, max_seconds):
    candidates = []
    for i in range(first, len(words)):
        dur = words[i]["end"] - shot_start
        if dur > max_seconds and i > first:
            break
        next_line = i + 1 == len(words) or words[i+1]["line"] != words[i]["line"]
        punctuation = words[i]["word"].endswith(("।", ".", "?", "!", "؟"))
        # VO line boundaries matter more than arbitrary clock cuts.
        score = abs(dur - target) - (0.48 if next_line else 0) - (0.15 if punctuation else 0)
        if dur < 2.9 and i + 1 < len(words):
            score += 4.0
        candidates.append((score, i))
    if not candidates:
        return first
    return min(candidates)[1]


def build(words, full_duration, target=4.5, max_seconds=5.5):
    if not words:
        raise ValueError("No words in WORDS.tsv")
    if full_duration + 0.35 < words[-1]["end"]:
        raise ValueError("VO end is later than the supplied audio duration")
    groups, first, start = [], 0, 0.0
    while first < len(words):
        last = break_at(words, first, start, target, max_seconds)
        boundary = words[last]["end"]
        groups.append((start, boundary, words[first:last+1]))
        first = last + 1
        start = boundary
    # Ensure narration tail and trailing silence have a visual.
    st, _, ww = groups[-1]
    groups[-1] = (st, full_duration, ww)
    if len(groups) > 1 and (groups[-1][1] - groups[-1][0] < 2.7):
        left, _, a = groups[-2]
        _, right, b = groups[-1]
        combined = a + b
        if right - left <= max_seconds:
            # A longer still beat is better than a sub-second jarring tail.
            groups[-2:] = [(left, right, combined)]
        else:
            # Rebalance into two natural, voice-bound shots rather than creating
            # a single 7s+ static-feeling beat just to avoid a short final shot.
            positions = [(abs(w["end"] - (left + right) / 2), i) for i, w in enumerate(combined[:-1])
                         if 2.7 <= w["end"] - left <= max_seconds
                         and 2.7 <= right - w["end"] <= max_seconds]
            if positions:
                _, j = min(positions)
                split = combined[j]["end"]
                groups[-2:] = [(left, split, combined[:j+1]), (split, right, combined[j+1:])]
            # Otherwise preserve existing data; do not destroy two real speech segments.
    out = []
    for i, (st, en, group) in enumerate(groups, 1):
        if en <= st:
            continue
        out.append({
            "id": f"{i:03d}", "start": f"{st:.3f}", "end": f"{en:.3f}",
            "voice_excerpt": " ".join(w["word"] for w in group),
            "image_prompt": "", "image": f"history/images/{i:03d}.png", "video": "",
            "motion": MOTIONS[(i - 1) % len(MOTIONS)], "era": "", "location": "", "source": "",
            "notes": "Write a historically verified full-frame cinematic visual matched to these spoken words; no text."
        })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--words", default="WORDS.tsv")
    ap.add_argument("--audio", default="", help="Voice file; defaults to VO.wav then mix.wav")
    ap.add_argument("--output", default="BEATS.tsv")
    ap.add_argument("--target", type=float, default=4.5)
    ap.add_argument("--max-seconds", type=float, default=5.5)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if not 2.9 <= args.target < args.max_seconds <= 8:
        ap.error("Choose 2.9 <= target < max-seconds <= 8")
    if Path(args.output).exists() and not args.force:
        ap.error(f"{args.output} already exists; edit it or pass --force to overwrite")
    audio = args.audio or next((p for p in ("VO.wav", "mix.wav") if os.path.isfile(p)), "")
    if not audio:
        ap.error("Missing VO.wav or mix.wav; real audio timing is mandatory")
    data = build(read_words(args.words), duration_of(audio), args.target, args.max_seconds)
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS, delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(data)
    print(f"Created {args.output}: {len(data)} voice-synchronized shots, no on-screen text. Fill image_prompt + historical research fields before generating pictures.")
    for r in data[:6]:
        print(f"  {r['id']}  {r['start']}–{r['end']}  {r['voice_excerpt'][:55]}")

if __name__ == "__main__":
    main()
