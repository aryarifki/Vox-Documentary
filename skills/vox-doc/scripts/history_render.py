"""Render a text-free history documentary from voiced BEATS.tsv and cinematic still images.

This program NEVER adds titles, captions, labels, subtitles, lower-thirds, logos,
watermarks or text overlays. Input artwork must also be checked for stray text.
The movement is real camera motion (Ken Burns), NOT AI character/cloth animation.
For lifelike action, supply independently generated video beats with -- video files
via a separate editor; the still-image route does not claim motion that it lacks.

Run from project directory:
    python path/to/history_render.py validate
    python path/to/history_render.py shots
    python path/to/history_render.py master
    python path/to/history_render.py all

Optional: --width 1080 --height 1920 (vertical), --fps 24, --force.
The narration mix.wav (or VO.wav) stays synchronized to exact shot boundaries.
"""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys

MOTIONS = {"push_in", "pull_out", "pan_left", "pan_right", "rise", "drift"}


def run(cmd):
    try:
        return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError("Command failed:\n" + " ".join(map(str, cmd)) + "\n" + (e.stderr or e.stdout)[-2500:]) from e


def duration(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)])
    return float(p.stdout.strip())


def probe_dimensions(path):
    p = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(path)])
    return tuple(map(int, p.stdout.strip().split("x")))


def read_beats(path, audio_duration, fps):
    with open(path, newline="", encoding="utf-8-sig") as f:
        beats = list(csv.DictReader(f, delimiter="\t"))
    required = {"id", "start", "end", "image", "motion", "voice_excerpt"}
    if not beats or not required.issubset(beats[0]):
        raise ValueError("BEATS.tsv must include id, start, end, image, motion and voice_excerpt")
    frames = round(audio_duration * fps)
    prev_end = 0
    ids = set()
    for r in beats:
        sid = r["id"].strip()
        if not sid or sid in ids:
            raise ValueError(f"Duplicate/empty beat id: {sid}")
        ids.add(sid)
        start, end = float(r["start"]), float(r["end"])
        f0, f1 = round(start * fps), round(end * fps)
        if f0 != prev_end:
            raise ValueError(f"Gap/overlap before beat {sid}: expected frame {prev_end}, got {f0}. Fix BEATS.tsv timing.")
        if f1 <= f0:
            raise ValueError(f"Zero/negative length beat {sid}")
        if f1 > frames + 1:
            raise ValueError(f"Beat {sid} extends past narration audio")
        if r["motion"] not in MOTIONS:
            raise ValueError(f"Bad motion {r['motion']} in beat {sid}. Allowed: {sorted(MOTIONS)}")
        path = Path(r["image"])
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Image paths must be relative to the project: {path}")
        video = Path(r.get("video", "") or ".")
        has_video = bool(r.get("video", "").strip())
        if has_video and (video.is_absolute() or ".." in video.parts):
            raise ValueError(f"Video paths must be relative to project: {video}")
        if has_video and not video.is_file():
            raise FileNotFoundError(f"Missing video for beat {sid}: {video}")
        if not has_video and not path.is_file():
            raise FileNotFoundError(f"Missing image for beat {sid}: {path}")
        if has_video and duration(video) + 0.01 < (f1-f0)/fps:
            raise ValueError(f"Scene {sid} video is too short for its voice duration; generate a longer video or use a still image")
        r["f0"], r["f1"] = f0, f1
        prev_end = f1
    if abs(prev_end - frames) > 1:
        raise ValueError(f"Timeline ends at frame {prev_end} but narration ends at {frames}; adjust last beat end")
    return beats


def motion_filter(m, frames, w, h, fps):
    # Full-frame source is first cropped to the target aspect ratio. All frames animate;
    # no default still/static shots. on = output frame count in FFmpeg zoompan.
    t = f"(on/{max(1, frames-1)})"
    if m == "push_in":
        z = f"1.02+0.11*{t}"
        x, y = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    elif m == "pull_out":
        z = f"1.13-0.11*{t}"
        x, y = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    elif m == "pan_left":
        z = "1.14"
        x, y = f"(iw-iw/zoom)*(0.9-0.8*{t})", "(ih-ih/zoom)*0.48"
    elif m == "pan_right":
        z = "1.14"
        x, y = f"(iw-iw/zoom)*(0.1+0.8*{t})", "(ih-ih/zoom)*0.48"
    elif m == "rise":
        z = "1.13"
        x, y = "(iw-iw/zoom)*0.48", f"(ih-ih/zoom)*(0.84-0.68*{t})"
    else:  # drift
        z = f"1.06+0.045*{t}"
        x, y = f"(iw-iw/zoom)*(0.42+0.18*{t})", f"(ih-ih/zoom)*(0.45+0.08*{t})"
    # Scaling/cropping guarantees all portrait/landscape originals fill the frame.
    sw = int(w * 1.20) // 2 * 2
    sh = int(h * 1.20) // 2 * 2
    return (f"scale={sw}:{sh}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={sw}:{sh},"
            f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={w}x{h}:fps={fps},"
            "eq=contrast=1.025:saturation=0.96,format=yuv420p")


def clip(beat, args):
    frames = beat["f1"] - beat["f0"]
    target = Path("history/shots") / (beat["id"] + ".mp4")
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and not args.force:
        if abs(duration(target) - frames / args.fps) < 0.06 and probe_dimensions(target) == (args.width, args.height):
            print("reuse", target)
            return target
    if beat.get("video", "").strip():
        # True moving image-to-video footage. Never preserve generated dialogue,
        # captions or background music; original master narration remains authoritative.
        vf = (f"fps={args.fps},scale={args.width}:{args.height}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop={args.width}:{args.height},format=yuv420p")
        inp = ["-i", beat["video"]]
    else:
        vf = motion_filter(beat["motion"], frames, args.width, args.height, args.fps)
        inp = ["-loop", "1", "-framerate", str(args.fps), "-i", beat["image"]]
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inp + [
         "-vf", vf, "-frames:v", str(frames), "-an", "-c:v", "libx264",
         "-preset", args.preset, "-crf", str(args.crf), "-pix_fmt", "yuv420p", "-r", str(args.fps),
         "-threads", str(args.threads), str(target)])
    print(f"beat {beat['id']}: {frames/args.fps:.2f}s  {'true motion video' if beat.get('video') else beat['motion']}  {target}")
    return target


def master(beats, audio, args):
    shots = [Path("history/shots") / (r["id"] + ".mp4") for r in beats]
    for p, r in zip(shots, beats):
        if not p.exists():
            raise FileNotFoundError(f"Need shot {p}; first run 'shots' or 'all'")
        if abs(duration(p) - (r["f1"] - r["f0"]) / args.fps) > 0.07:
            raise ValueError(f"Stale shot {p}; rerun shots --force")
    out = Path(args.output or (Path.cwd().name.replace(" ", "_") + "_history.mp4"))
    if out.resolve() == Path(audio).resolve():
        raise ValueError("Output path cannot overwrite audio")
    out.parent.mkdir(parents=True, exist_ok=True)
    manifest = Path("history") / "concat.txt"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    # ffmpeg concat demuxer requires escaped absolute file names.
    manifest.write_text("".join("file '" + str(p.resolve()).replace("'", "'\\''") + "'\n" for p in shots), encoding="utf-8")
    silent = Path("history") / "silent_join.mp4"
    try:
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(manifest),
             "-c", "copy", str(silent)])
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(silent), "-i", audio,
             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", str(out)])
        d = duration(out)
        if abs(d - duration(audio)) > 0.22:
            raise RuntimeError(f"Master is {d:.2f}s but voice is {duration(audio):.2f}s: check shot/audio timing")
        print(f"MASTER: {out.resolve()} ({d:.2f}s, no generated text or captions)")
    finally:
        manifest.unlink(missing_ok=True)
        silent.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=("validate", "shots", "master", "all"))
    ap.add_argument("--beats", default="BEATS.tsv")
    ap.add_argument("--audio", default="", help="mix.wav or VO.wav, default mix.wav if available")
    ap.add_argument("--output", default="")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--preset", default="medium", choices=("ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow"))
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if min(a.width, a.height, a.fps) <= 0 or a.width % 2 or a.height % 2:
        ap.error("Width and height must be positive even numbers; fps must be positive")
    audio = a.audio or next((f for f in ("mix.wav", "VO.wav") if Path(f).is_file()), "")
    if not audio:
        ap.error("Need audio: mix.wav or VO.wav")
    bs = read_beats(a.beats, duration(audio), a.fps)
    print(f"Validated: {len(bs)} shots; {bs[-1]['f1']/a.fps:.2f}s; audio={audio}; ALL shots have camera movement or actual video motion; NO text overlays")
    if a.command in ("shots", "all"):
        for b in bs:
            clip(b, a)
    if a.command in ("master", "all"):
        master(bs, audio, a)

if __name__ == "__main__":
    main()
