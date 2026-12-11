# Historical video quality review (use on EVERY 4–5s beat)

For each `BEATS.tsv` row:

1. Listen to the exact `voice_excerpt`. Check the image depicts its actual named person/object/action/cause in correct period and geography. If VO mentions a date, mention it orally, **NOT as writing in the image**.
2. Check visual prompt's era/location/source and neighboring appearance of recurring characters; carry skin/hair/clothes/age and distinguishing traits between scenes. No reuse of the same generic background for unrelated causes/events.
3. No AI-generated captions, labels, inscription lookalikes, quotes, signs, dates, watermark or modern clothing. Refuse/regenerate if the model put lettering INTO the pixels. The code only prevents editor-created text, not source image text.
4. Camera must move continuously for still images; use different subtle moves across shots. True movement (walking, water, dust, flags etc.) requires a separately generated `video` asset, as Ken Burns does not physically animate objects.
5. Shot start/end must be contiguous and match word/phrase timing, usually 4–5 seconds; do not cut on a sentence that would be confusing. `history_render.py validate` rejects time gaps/overlaps and missing assets.
6. Sound effects are sparse; narration easy to hear. Hook grabs attention in 15–20s and later story resolves the promised question. Keep no audible duplicate narration in true-motion clips (renderer mutes them).
7. Watch final MP4 from start to finish. Confirm no auto subtitles/labels, no wrong dates or fabricated historical assertions. The contact sheet is for internal review only and may have scene IDs outside the exported movie.
