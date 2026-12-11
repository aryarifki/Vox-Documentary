# History Documentary v2 — Changes from `vox-doc(1).zip`

The original `vox-doc` skill folder name is preserved for compatible installation and resuming existing projects. No sound-effect or music assets were intentionally removed.

## Main requested fixes

**Default video style**: high-quality full-frame cinematic historical reconstruction, not flat Vox-style editorial cut-outs. Original magenta cutout templates remain for explicit optional legacy mode.

**No accidental editor-generated text**: the NEW `history_render.py` never writes captions, subtitles, labels or ASS title tracks. The old `render.py` now disables all `text` cues and captions by default; explicit `--with-text` is required to restore legacy text. AI-created words *inside* source pixels still require review/regeneration.

**Continuous animation**: still images use six subtle, frame-by-frame cinema camera animations; the optional `video` field in BEATS.tsv accepts actual motion clips (muted and cut to match VO), avoiding false claims that Ken Burns moves characters.

**VO-locked ~4–5 second beats**: `history_beats.py` uses word-alignment and real audio duration, prefers narration line breaks, preserves contiguous time, and rebalances an awkward short final beat. Never overwrite curated BEATS.tsv except using explicit `--force`.

**Professional historical storytelling**: rewritten `SKILL.md` and `PLAYBOOK.md` request an engaging but fact-based ~15–20 second hook, chronologically understandable explanation, suspense without misinformation, evidence sourcing, matched scene prompts, character/era/location consistency and quality-focused sound editing.

**Internal review sheet**: `history_qc.py` creates a separately labeled reference sheet; no identifiers are burned into the final film.

## New code files

- `skills/vox-doc/scripts/history_beats.py`
- `skills/vox-doc/scripts/history_images.py`
- `skills/vox-doc/scripts/history_render.py`
- `skills/vox-doc/scripts/history_qc.py`

## New documentation

- Updated root `CLAUDE.md`, `START_HERE.txt`
- Updated `skills/vox-doc/SKILL.md`, `PLAYBOOK.md`, `SETUP.md`
- `skills/vox-doc/LEGACY_PLAYBOOK.md` and `LEGACY_SETUP.md`: archived versions
- `skills/vox-doc/example_history/BEATS_EXAMPLE.tsv` and `PROMPT_QC.md`

## Tested locally

- Python compilation of all added/edited scripts.
- Audio-timed storyboard creation for multiple durations, including a five-minute simulated narration.
- `history_render.py` still shots with push/slide motion, true motion video shot, master file with audio, ffprobe showing video/audio only, and `history_qc.py` contact sheet.
- Legacy renderer `selfcheck` and no-caption ASS generation in default mode.

Not tested in this sandbox: an actual logged-in user's Flow Connector image-generation session or a real historical film with user narration. Those require the local installed Flow extension, story/audio/media and visual review on the user's machine. Also, no image-generation prompt alone can guarantee zero accidental lettering.
