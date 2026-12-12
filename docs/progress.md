# Progress

## 2026-12-09 - Project set up
Finished:
- Read the Yamato PSX, Macross Plus, Macross VF-X1/VF-X2, Gatchaman PS1 and Tatsunoko Fight docs; this project
  is set up the same way (CLAUDE.md, NOTES.md, docs/PLAN.md, DECISIONS.md, GLOSSARY.md, REVIEW_LOG.md).
- Checksums of both original tracks recorded in NOTES.md.
- Release repo github.com/shadwolf-labs/ranmabr-psx1-en exists, public, empty.
User decisions (docs/PLAN.md): Viz names; fight shouts / move names not subtitled; no git until finished;
  set up only for now.
- First copy did not match Redump; the user replaced it with the Redump dump, now verified: both tracks match
  Redump's MD5 and SHA-1, and the .cue matches Redump's (NOTES.md).
On hold: the user asked not to start the project work yet (2026-12-09).
Next (when the user says go): copy tools from Tatsunoko Fight / Macross VFX1 (disc.py, cdsector.py,
  build_disc.py, paths.py, sjisscan.py, timscan.py, xasplit.py ...), extract the disc, identical rebuild,
  boot and map the game flow, text / picture / voice survey.

## 2026-12-11 - Start: tools, disc, survey (project moved to Downloads\claude\Ranma BR PSX)
Finished:
- Docs copied from D:\claude\Ranma PSX; CLAUDE.md paths updated (reference projects on D:\claude, Tatsunoko
  Fight and Space Griffon next door). The disc here = the Redump dump (md5 of both tracks checked again).
- Tools copied from Tatsunoko Fight (generic ones in tools/, Tatsunoko-only ones in tools/from_tf/ as templates);
  new tools/paths.py; build_disc.py adapted (RB_ prefix, skips the RANMA.STS/XAS streams in --all).
- Disc extracted (work/disc). Identical rebuild = original md5 on both tracks (check disc deleted after).
- Game flow mapped in PCSX-Redux (NOTES.md): menus, option screen, character select, VS, fights, continue
  are already ENGLISH. Japanese left: story dialogue voices (no text on screen), movie speech, staff roll movie,
  title-screen logo + copyright lines, memory-card messages (program text).
- tools/xaclips.py: the voice file cut into 139 clips (work/audio/xas). The program's file table gives the
  developers' names: one voiced story route per fighter (AK_, GM_, HA_ ...), 8 endings, music, answering-machine
  gags (NOTES.md). The 14 movies split to work/movies (thumbnails captures/movies/all.png).
- Whisper large-v3 running on all clips (work/audio/asr_v3).
Learned: unlike Tatsunoko Fight, nearly all on-screen text is already English; this is mostly a subtitle job
  (voice + movies), like the Macross VF-X voice subtitles.
Not yet: large-v2 / turbo passes and the movie audio; winning a fight (win screens not seen); how the game
  starts each voice clip (the program's per-group tables, NOTES.md) = where the subtitle hook goes; the
  RANMA.BNS archive format; whether the Japanese debug option menu can ever be shown.
Next: finish the three Whisper passes, merge, check and translate into script/Ranma_script.xlsx; find the
  voice-play routine; title-screen picture; memory-card messages.
- (later) Speech recognition finished: three Whisper models on the 139 voice clips and the 14 movies, merged
  (script/ja/asr_merged.tsv: 669 lines, 136 with low agreement). tools/make_script.py -> script/voices.tsv
  (520 dialogue lines, music left out) and script/movies.tsv (97 lines); tools/export_script.py ->
  script/Ranma_script.xlsx (yellow = models disagreed). English column still empty.
- Voice-play routine found in the program ($800353C0, NOTES.md): one hook point for all voice subtitles.
Story so far (from the transcripts): Kuno invites everyone to "Kuno Island" (the old oni island of the Momotaro
  legend) to hunt the "Oni's treasure"; Rouge takes a hostage in each story opening; the treasure is an oni's
  soul whose name sounds like 信号機 "traffic light" (running gag), sealed in the 八分眼 (HACHIBU movie) - exact
  names to confirm. Each of the 8 fighters has a story route (_A before / _B after the fights?) and an ending.
Next: translate script/voices.tsv and movies.tsv (glossary for Rouge, the treasure, Kuno Island); prove the
  voice hook with one subtitle in the emulator; title-screen picture; memory-card messages.

## 2026-12-11/12 (overnight, unattended)
Finished:
- Whole script translated (script/voices.tsv 520 lines, script/movies.tsv 97 lines, xlsx regenerated); staff-roll
  song left out per the rules.
- Voice subtitles (tools/voicesubs.py): hook on the three calls of the voice routine + on DrawOTag; English on a
  black box at the bottom, timed by the game's VSync counter. 640 voice lines + 95 movie lines fit in memory.
- Movie subtitles: the movie player is hooked at set-up ($80090080) and at each strip upload ($80090634); the
  text is painted into the picture strips.
- tools/build.py (`disc NAME` = test disc, `memtest DIR` = patch a running emulator from a save state).
- Test disc test_vs2/RB_vs2.cue. Checked: PCSX-Redux - boots to the title, Ranma's story opening scene shows all
  lines in time (captures/vt1), story intro movie STORYOP subtitled (captures/mv3); DuckStation - boots, attract
  DEMO movie subtitled (captures/ds2), in-game drawing checked by forcing a clip during an attract fight
  (captures/dsv). Not yet checked: real voice timing in DuckStation through a story scene, the endings, CD speed.
- tools/ds_run.py (DuckStation runs timed by the game's own frame counter), ds_gdb pad hook for this game
  ($8002F670, buffer $80074A50), tools/ds_voicetest.py.
Learned: the start-up code zeroes $80061488-$800794E4, so "empty" memory there only stays ours if that loop is
  shortened (first test disc crashed at the PlayStation logo). The heap starts at $800794E4 (do not use).
Next: title screen ("Translation by shadwolf-labs", logo/copyright), staff roll English names, memory-card
  messages, then a full story run per character for timing review.
- (later) Title screen: English copyright lines + "Translation by shadwolf-labs" (tools/titlepic.py, patches the
  picture in RANMA.BNS). Checked in PCSX-Redux (captures/tt5).
- Memory-card messages in English (tools/memcard.py, 22 strings, full-width letters). Checked in PCSX-Redux:
  "Reading card", "Load saved data?" (captures/mc, mc2). The rest (save/format errors) not seen yet.
- Staff roll: 29 English caption cards (script/staff.tsv, transcribed from the movie frames), shown on a black
  box while each section scrolls past. Checked in PCSX-Redux by playing the staff movie in place of the story
  intro (captures/st). The cards from Voice Cast onward come up to ~3 s before their section reaches mid-screen
  (more names than time); 18 name readings are guesses (NOTE column, e.g. 盛 武源, 萬木史生, 江本徳泉).
- tools/build.py memtest now writes our memory blocks whole (stale data from an older build in a save state
  had made letters look damaged - a test problem only, not on the disc).
- Current test disc: test_vs5/RB_vs5.cue (everything above).
Needs the user:
  1. Review: start with the story intro movie (Story Mode -> NO) and Ranma's opening scene, then the title screen.
  2. Keep the らんま logo as is? (recommended: yes - it's the series logo, English text is all around it)
  3. Staff roll: caption cards OK, or do you want something closer to Yamato? Uncertain name readings listed in
     script/staff.tsv NOTE column.
  4. Memory-card save-file title (shown only in the console's card manager) left in Japanese - OK?
Next: play each character's story route through to the ending (all voice scenes + ending movie) for timing;
  win screens; answering-machine (RUSUDEN) clips; add staff.tsv to the xlsx.

## 2026-12-12 (day) - user's answers: English logo, English save name, story runs
User: 1) replace the logo with a Viz-style English one; 2) staff caption cards OK; 3) save name must be English
if possible; then play each character's story.
Finished:
- Title logo: らんま -> "RANMA" in bouncy letters coloured like the original (tools/logopic.py, RANMA.BNS TIM
  0x2BC0D98). Checked in PCSX-Redux (captures/tt6, tt8).
- Save-file name "Ranma 1/2 Battle Renaissance" (full-width, moved to our spare memory $80076BC0; tools/memcard.py).
  Checked in PCSX-Redux: Options > Memory Card > Save -> "Save complete.", card file title is English, loads back
  ("Load complete."). Also seen: "No file found.", "Load saved data?" (captures/sv).
- Story auto-player for PCSX-Redux (tools/redux/drive.lua `auto`): in fights keeps 1P's health full and 2P's at 1
  (health at $800C7A5C/$800C7A5E, 0-192; fight clock $800C95B0), presses nothing in scenes, steers the island map.
  All 8 characters run in parallel (captures/story_runs/*, save states every 20000 frames).
- Found + translated: 25 island-map signboards (secret moves, "Answering Machine Stop", "Hachibu Rock Found!!"),
  4-bit overlay TIMs in RANMA.BNS (tools/signs.py; Signboards sheet in the xlsx; terms in GLOSSARY). Checked in game.
- Found + fixed: the EXTRA VOICE menu (answering-machine messages, RUSUDEN) had no subtitles - that screen draws
  with the game's own routine $8001C28C, now hooked too (and a once-per-frame guard). Checked in PCSX-Redux
  (captures/ev3); story scenes re-checked (captures/vt8); DuckStation re-checked with a forced clip (captures/dsv8).
  The EXTRA VOICE screen itself not yet seen in DuckStation.
- Story scenes seen subtitled: every pre/post-fight scene the runs reached for all 8 characters; Happosai's whole
  story to the final Signaloni scene (captures/story_runs/happosai).
- Current test disc: test_vs8/RB_vs8.cue (everything above).
Learned: the map needs RIGHT turns before CIRCLE to reach later opponents; after the last fight the game goes back
  to the title without an ending movie in our runs (ending movies checked separately by playing them in the
  intro's slot).
Needs the user:
  1. Signboard English (xlsx "Signboards" sheet): move names are literal translations - OK?
  2. Logo look (title screen).
- All 8 ending movies play with English subtitles (played in the story intro's slot; captures/ed/*.png).
- Shampoo's ending: stall sign captioned "TARGET GAME - 100 YEN A TRY" (checked, captures/ed/sha9).
- Endings are reached in normal play: Happosai's run showed his ending movie subtitled after the last scene
  (frame 66000; my first look skipped that frame). Code: $80091C1C plays movie (character+3) then the staff roll.
- Auto-player got stuck in the EXTRA VOICE menu (RIGHT only switches columns): CROSS leaves it and does nothing on
  the map, so every map attempt now starts with CROSS. Seven runs restarted from their 120000-frame states
  (captures/story3).
- Test disc now test_vs9 (vs8 kept while the user reviews it in DuckStation; delete after).
- story3 runs (110000 frames each, 7 characters in parallel): every voiced scene outside fights had subtitles
  (storycheck; the only gaps were a clip already playing when a save state loaded = test artifact).
  Endings reached in normal play: Happosai, Ranma, Akane, Kuno, Shampoo; Ryoga's final Rouge scene fully
  subtitled, then his ending/staff roll were skipped by the auto-player's button presses (movies skip on a button).
  After an ending the auto-player starts a new story with whoever the cursor is on (Kumon/Genma runs replayed
  Kuno). All 8 ending movies were checked whole separately (captures/ed).
Not checked by me: EXTRA VOICE screen in DuckStation (asked the user to look during their review).
Next: user's review notes; then remaining polish (win screens survey), CD-speed/real-hardware considerations,
  release prep when the user says the game is done.

## 2026-12-12 - Version 1.0 released (user: "We're calling it a release. Please push to github")
User approved: signboard English (glossary now "approved"), the RANMA logo. EXTRA VOICE screen in DuckStation:
  no report back from the user (checked in PCSX-Redux only).
- Release disc = test_vs9 byte for byte (Track 1 sha1 3f5ecd9e...; Track 2 unchanged). tools/release.py (adapted from
  Tatsunoko Fight) + tools/vcdiff.py: patch 0.9 MB in work/release/, checked by applying it to the original.
- Public English-only script in script/english/ (voices, movies, staff; no Japanese); the build falls back to it when
  the full script/*.tsv are absent (checked: identical program). Signboard Japanese moved to script/signs_ja.txt
  (not in git). README with screenshots (screenshots/). Git init + push to shadwolf-labs/ranmabr-psx1-en, release v1.0.
Next (only if the user wants): fixes from player reports -> v1.1 with tools/release.py; delete test_vs8 once the user
  has closed DuckStation.
- Clean-up after release (user asked): deleted test_vs8, test_vs9 (= the patched disc; recreate with the patch or
  tools/build.py), all old captures (screenshots, run logs, old save states), work/peek, work/release/check_patched.bin.
  Kept: original disc, work/disc + work/audio + work/movies (needed to rebuild), work/release (the 1.0 patch), and five
  PCSX-Redux save states in captures/states (character select, map early/late, story load question, EXTRA VOICE menu).
