# One-time setup — History Documentary v2

This replaces the original 10-step Vox setup as the default. The old setup reference is archived as `LEGACY_SETUP.md`. Do not require HyperFrames, Remotion, label fonts or a magenta-key cutout pipeline for a text-free realistic historical video.

## Required local tools

1. Python 3.11+ (`python --version`); `python -m pip install pillow numpy scipy soundfile faster-whisper`. On Windows ensure Python is on PATH.
2. FFmpeg and FFprobe (`ffmpeg -version`, `ffprobe -version`), available on PATH with libx264 and AAC encoders. Render script is plain Python + FFmpeg.
3. A voice option from the existing companion `vox-doc-sound/SKILL.md`, such as the user's own narration, Kokoro/Indic Parler depending on language and machine, or a user-configured service. Use the same sound skill to build `VO.wav`, `VO.tsv`, align words, and create `mix.wav`. Never ask for API keys in chat.
4. To create images inside Flow, the user must first install their local Flow Connector using the connector extension's OWN setup instructions. Check `flow-auto --version`, then once the browser is ready `flow-auto doctor --site flow`. If either fails, give the actual error and let the user finish installation; do not invent Flow URLs or CLI commands. The image generator uses the CLI pattern bundled in `scripts/elements.py`, but available flags must still match the locally installed version.
5. For actual moving historical video shots, use any available verified video tool and save reviewed MP4s under `history/videos/`. **Optional**: still images already get camera motion automatically. Do not assert that a particular Flow video endpoint works without examining the installed `flow-auto` CLI help.

## Immediate local checks

From an empty working project directory:

```bash
python <skill>/scripts/history_beats.py --help
python <skill>/scripts/history_images.py --help
python <skill>/scripts/history_render.py --help
python <skill>/scripts/history_qc.py --help
```

After creating a real `WORDS.tsv`, `VO.wav` and image prompts:

```bash
python <skill>/scripts/history_beats.py
# Edit BEATS.tsv for prompt, source, era and location per VO beat.
python <skill>/scripts/history_images.py --check
python <skill>/scripts/history_images.py
python <skill>/scripts/history_render.py validate
python <skill>/scripts/history_render.py all
python <skill>/scripts/history_qc.py
```

Use `--force` on `history_beats.py` only when it is acceptable to LOSE edits in BEATS.tsv. On `history_render.py`, `--force` regenerates shots after changed images/motions.

## Project setup/status

Keep projects under `~/VoxDoc/<subject>/`. Track setup in `~/.claude/skills/vox-doc/SETUP_STATUS.md` (create it if absent) and project progress in `<project>/PROGRESS.md`. Never delete an existing status file or user music/artwork. No required registration for HyperFrames, Remotion or arbitrary third-party services.

### Avoiding text

Render v2 source code has no subtitle writer, text compositor or ASS overlay anywhere in its HISTORY pathway. A generator may still *draw* text into the photograph itself. Manually review every image/video for writing and replace or regenerate source media. The old `render.py` legacy mode has no text overlays unless explicitly run with `--with-text`.
