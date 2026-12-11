# HISTORY DOC v2: installer / instructions for Claude Code

This is the upgraded version of the earlier `vox-doc` archive. Its **default mode is a cinematic HISTORY DOCUMENTARY**, not Vox vector/cutout explainer. The folder name `vox-doc` is kept only for backward compatibility with existing installs.

When the user opens this unzipped folder in Claude Code and says "start", "continue", "install history doc" or provides a historical topic:

1. Install / update `skills/vox-doc/` into `~/.claude/skills/vox-doc/` and `skills/vox-doc-sound/` into `~/.claude/skills/vox-doc-sound/` (Windows: `%USERPROFILE%\.claude\skills\`). **Copy/merge, never delete user-created files** such as `.env`, `SETUP_STATUS.md`, projects, `CATALOG.tsv`, or custom media. The existing skill and sound libraries remain usable.
2. Read the NEW `skills/vox-doc/SKILL.md` and `PLAYBOOK.md`, then follow the history-first workflow and check setup using `SETUP.md`.
3. The user's top priority: **No automatic text, subtitles, captions, lower thirds, names, dates, labels, intros with lettering, watermarks or on-screen writing.** Do not burn any text into the exported video. `BEATS.tsv` can contain text for INTERNAL instructions only. Visually inspect AI-generated images/video because unwanted writing may already be baked into source media.
4. Timing must be locked to the recorded narration using `WORDS.tsv`; use visual beats near 4–5 seconds and change based on meaningful voiced concepts. Add subtle camera animation on EVERY still or use period-consistent, properly reviewed moving footage in `history/videos/`. Do not claim that camera pan/zoom makes people themselves move.
5. Make a history video that can hold an audience: 15–20 second curiosity hook, clear story, chronologically consistent explanations, shot-specific visual evidence, mini-turns every 30–45 seconds, truthful historical claims, suitable music/SFX, clear voice.
6. Flow Connector prerequisites: only check a real local command (`flow-auto --version`, later `flow-auto doctor --site flow`). If missing, give the exact limitation; do not invent URLs, subscriptions or commands, and do not ask for secrets in chat.
7. Speak to the user in Hindi/Hinglish when appropriate; explain in simple language. No need to require the user to answer multiple preliminary questions if a topic and duration have already been supplied.

The old Vox method is archived under `skills/vox-doc/LEGACY_PLAYBOOK.md` and only chosen on **explicit request**; even its renderer now disables burned-in text by default.
