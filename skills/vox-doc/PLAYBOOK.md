# Cinematic History Documentary Playbook v2 — VO-Synced, Animated, Text-Free

This REPLACES the former flat `Vox` paper-cutout look as the DEFAULT. The previous directions are preserved as `LEGACY_PLAYBOOK.md` for explicitly requested older-style videos.

## The creative standard

A viewer must understand the history **by listening and watching**, not by reading text on screen. Choose the location, era, person, action, cause and consequence appropriate to each spoken passage; not random aesthetic B-roll. Every photo is composed like a historical feature film. Never insert captions, dates, titles, overlays or labels into the rendered video. If the source generator embeds accidental writing, regenerate, reframe, or substitute the image/clip.

### Story structure (for a typical five-minute Hindi history film)

- **0:00–0:20: gripping hook** — a concrete strange event, tension or surprising conflict, visual action right in the first 1–2 sec. Use 3–5 cinematic shots and a strong question; never lie or reveal the whole conclusion.
- **0:20–0:50: who, where, when** — establish location, people and stakes with explainable, source-checked context.
- **0:50–2:30: causes and buildup** — coherent visual chronology, location changes explained, timelines retained within the VO rather than on-screen titles. The narration says names/years clearly.
- **2:30–4:15: the central event and consequence** — what actually happened, who made decisions, evidence, conflicting claims explicitly presented where relevant. Use natural visual motion not generic cutout diagrams.
- **4:15–5:00: reveal, significance, closing** — return to the question raised in the hook, provide the earned answer, memorable non-clickbait ending.

These timings are an editorial starting point only; preserve actual user runtime. Refresh the viewer's curiosity with an evidence reveal, contrast or consequence every ~30–45 sec. Avoid jarring scene jumps, repetitive drone shots, or shots unrelated to the exact VO.

## Research → narration → visually meaningful beats

1. Research **before** writing confident historic claims: verify dates, places, people, period clothing, material culture and geography. Use `RESEARCH.md` with linked supporting sources, uncertainty and decisions; mark reconstructions as reconstructions in internal planning. Avoid making a mythical or disputed claim sound like documented fact.
2. Write `SCRIPT.md` in natural spoken Hindi (Devanagari for voice where appropriate). One line per breath/idea; avoid unnatural pauses. User-specified narration language wins. Build `LINES.tsv` (`id\ttext\tgap`) following the companion sound skill. The VO, not the visuals, carries every explanation and any requested dates.
3. Render `VO.wav` (including gaps) and `VO.tsv` with actual positions; align `WORDS.tsv` using the existing `align.py`. Listen and correct word alignment failures. If VO duration changes, remake the beat timeline.
4. Generate a ~4.5-second baseline: `python <skill>/scripts/history_beats.py`. It writes `BEATS.tsv`: `id, start, end, voice_excerpt, image_prompt, image, video, motion, era, location, source, notes`. Timings come from WORDS and the audio duration (not estimated word count). Manual edits must remain non-overlapping and contiguous, start at 0.0 and end at the audio duration.
5. The generated visual prompts deliberately start **empty**. The creator must fill them meaningfully from the narration and research. Never let a script invent detailed historical visuals from isolated words. Each image prompt in English must specify the era, place, environment, essential action, period wardrobe, props, angle, composition, natural light, one visual focus and consistency references. The narration stays Hindi if requested; visual prompts in English.
6. Default still assets `history/images/001.png`, `002.png`, etc. Use `python <skill>/scripts/history_images.py --check` to see which prompts/artifacts are missing. The generator makes full 16:9 scenes instead of chroma-key magenta objects. Current Flow Connector is required. Check `flow-auto doctor --site flow` and real `flow-auto` help before running. No invented login or URL steps.
7. For shots requiring **people moving, water flowing, horses running, armies marching or real cloth motion**: generate a period-accurate video clip with a VERIFIED available video tool, review, then write its path in the optional `video` column (e.g. `history/videos/003.mp4`). That clip is trimmed to VO-beat duration and muted. Never pass synthetic generated narration/music into the final mix. If no real-moving clip exists, camera animation on the still is honest but does not make subjects physically move.
8. `history_render.py` animates EVERY STILL continuously: push, pull, horizontal pan, slow rise or gentle drift. It supports both 16:9 and 9:16 by choosing dimensions. Film cuts happen at the exact planned voice timing, not on generic 8-second render chunks. A VO idea can span >1 shot, with a visually logical camera match. Avoid repeat of the same motion 3+ times in a row.
9. Mix sound from companion `vox-doc-sound`. Music sits beneath the voice, follows acts and tension, is selected for era/context (without pretending modern music is historically authentic). A hit or whoosh only where motivated. Confirm usage/licence; no automatic commercial licence guarantee for all media.
10. QC every still and generated video before using it. Look for pseudo-letters, strange fingers/faces, wrong age/costume, mixed centuries, incorrect flags, architectural impossibilities, inaccurate maps, repeated Flow outputs, irrelevant visuals and huge style shifts. Review sound sync and at least the first 20 seconds separately. Make a contact sheet (`history_qc.py`) and watch the final film; change bad beats and rerender.

## Hook example: historical mystery about the Qutub Minar (example only)

Narration: "दिल्ली की इस मीनार को हम रोज़ देखते हैं... लेकिन क्या इसकी कहानी सिर्फ़ एक सुल्तान से शुरू होती है? इसके पत्थरों में कई दौर की परतें छिपी हैं।" (Any named claims or dates must be verified before use.)

- 0–4.5 seconds: dramatic low-angle view of the Qutub Minar in dim morning haze, slowly pushing in, no writing on the image.
- 4.5–9 seconds: close detail of historical red-sandstone carving and stone texture, raking light, slow pan.
- 9–13.5 seconds: period reconstruction of skilled masons working with hand tools on early medieval stone architecture; historically consistent clothing and no anachronistic equipment, optionally actual character-motion video.
- 13.5–18 seconds: revealing scale of the tower and surrounding complex, camera withdraws to establish context.

Change these shots to match the ACTUAL final voice timings, not fixed example seconds. Avoid invented inscriptions, historically false depictions and pseudo-script appearing in the AI image.

## Master image prompt recipe (English)

`[EXACT narration-relevant place + event + year/era], cinematic photorealistic historical reenactment, [specific setting and landmark accurate for period], [period-accurate humans and costumes if needed], [physical action], [foreground/midground/background composition], [camera angle and focal length], [natural lighting, atmosphere, realistic stone/cloth/skin material], rich but believable color grading, widescreen 16:9, coherent with preceding and following shots. No modern objects. Absolutely no written content anywhere: no lettering, signs, numbers, subtitle, watermark, UI, captions, logos, invented inscriptions, labels, intro cards, dates or text. No flat-vector Vox style, collage or paper cut-out.`

## Optional image-to-video prompt recipe (English)

`Animate the supplied historical frame into a realistic [4–6]-second documentary shot. SAME architecture, protagonist appearance, outfit, era, light and position across frames. [Exactly ONE main physical action.] Cinematic steady [camera move], plausible micro-movement of hands/clothing/atmosphere only as relevant, consistent anatomy, no morphs or jumps. No captions/text/numbers/logos/watermarks or modern props. No dialogue, narration, voiceover, lip sync, subtitles, title cards, artificial sound effects or music.`

Generate at least as long as the VO beat to avoid slow-down/loop artifacts; the renderer enforces enough video duration.

## Example workflow

```text
~/VoxDoc/history-subject/
  PROGRESS.md, RESEARCH.md, CHARACTERS.md, SCRIPT.md, LINES.tsv
  VO.wav, VO.tsv, WORDS.tsv, BEATS.tsv, mix.wav
  history/images/001.png, 002.png ...
  history/videos/003.mp4                  # optional genuine motion
  history/shots/001.mp4, 002.mp4 ...
  history/QC_contact_sheet.jpg           # ONLY the internal review file has IDs
  history-subject_history.mp4            # final, NO text overlay
```

```bash
python <skill>/scripts/align.py
python <skill>/scripts/history_beats.py
# Edit BEATS.tsv: write historically grounded English image prompts, era/location, sources.
python <skill>/scripts/history_images.py --check
python <skill>/scripts/history_images.py
# Generate audio mix.wav separately using the companion sound skill.
python <skill>/scripts/history_render.py validate
python <skill>/scripts/history_render.py all
python <skill>/scripts/history_qc.py
```

If generated media already includes baked-in letters, code cannot erase those safely; replace source after looking at the full-resolution image/video. The code intentionally never overlays writing or subtitles itself.

## Review checklist

- [ ] Narration's historical claims and dates corroborated or qualified; no invented certainty
- [ ] Strong legitimate 15–20 sec hook that previews the right central question
- [ ] Every 4–5-sec beat maps to the exact VO phrase; cut follows meaning over the clock
- [ ] Consistent faces, era, clothing, architecture, geography and color over adjacent shots
- [ ] Every still has gentle camera movement; clips needing true movement use reviewed actual motion video
- [ ] No AI text in ANY image, no signs, badges, subtitles or logos baked into clips
- [ ] No generated text overlays in final video (renderer provides none)
- [ ] Voice always intelligible, music underneath, SFX not spammed, good pacing
- [ ] Internal contact sheet reviewed and full final audio-video watched
