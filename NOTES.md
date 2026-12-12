# Ranma 1/2 Battle Renaissance (PS1, Japan, SLPS-00522) - technical notes

## The dump (read-only, never modified) - Redump-verified 2026-12-09
Redump disc 18490 (http://redump.org/disc/18490/; https does not work there). EDC: No, write offset +2.
| File | Size | MD5 | SHA-1 |
|---|---|---|---|
| `Ranma 1-2 - Battle Renaissance (Japan) (Track 1).bin` (data, MODE2/2352) | 668,591,280 | c08b1a7027fae6fedeae5d326334471c | 648a4b05ca2d531aeaff68ce1afff5a13be52658 |
| `Ranma 1-2 - Battle Renaissance (Japan) (Track 2).bin` (CD audio, all silence) | 32,104,800 | 65aea234c174ee35fb574d981fe3fc4f | bd1fde88c2b79e3cf8821c969373460d51f3155a |
- CRC32 (Redump): Track 1 98653ffa, Track 2 9b94ea54. The .cue matches Redump's (Track 2 has a 2-s pregap:
  INDEX 00 00:00:00, INDEX 01 00:02:00).
- Track 2 is pure silence (all zero bytes); its md5 is the same as Tatsunoko Fight's Track 2.
- An earlier non-Redump copy (Track 1 2 s longer, different data-track bytes) was replaced by the user the same day.

## Disc files (tools/disc.py list, 2026-12-11)
- `SLPS_005.22` (768,000 B) - the program. SYSTEM.CNF: stack $801FFF00.
- `RANMA.BNS` (87 MB, Form 1) - data archive (starts with 3 zero sectors; 390 non-zero runs, sector-aligned).
  Format and index not studied yet. No readable Shift-JIS text in it (only binary false hits).
- `RANMA.STS` (75,482 raw sectors) - all 14 movies back to back (STR, 320x240, 15 fps, audio channel 1).
  Split by frame-number restart: tools-free script in progress notes; pieces in work/movies/mNN.str (+ .wav).
- `RANMA.XAS` (165,088 raw sectors) - XA audio, file 1, channels 0-9, 37.8 kHz stereo, 8-way interleave.
  tools/xaclips.py cuts it at end-of-record marks: 139 clips (work/audio/xas, index.tsv with sector ranges).
- `CDDA/DUMMY.DA` = track 2 (silence).
- Identical rebuild: tools/build_disc.py NAME --all gives the original md5 on both tracks (2026-12-11).

## Movies (RANMA.STS, start sector inside the file, length)
| # | start | length | content |
|---|---|---|---|
| m00 | 0 | 6 s | Rumic Soft logo (boot) |
| m01 | 911 | 53 s | opening (Tendo dojo, cast) |
| m02-m09 | 8846-42127 | 23-45 s | endings ED_AKA, ED_GEN, ED_HAP, ED_KUM, ED_KUN, ED_RAN, ED_RYO, ED_SHA |
| m10 | 46702 | 9 s | rocks breaking (seal?) |
| m11 | 48061 | 81 s | staff roll: Japanese credits rolling over grey footage |
| m12 | 60236 | 94 s | Story Mode intro (boat to the island, cast, campfire, construction, oni mask in the sky) |
| m13 | 74275 | 8 s | title logo intro (boot) |
Not yet checked which movies have speech (Whisper on work/movies/*.wav to do).

## Original file table in the program (file offset $51794.., 20-byte rows)
277 rows of 20 bytes from $8005FC9C: {LBA, size, size, clip table, name ptr} (name = LAST word of the row).
Accessors: $80034FBC lba(i), $80034FE4 size(i), $800350A0(i, channel) = clip end sector, $8003511C name(i),
$80035248(name) = index of a file. All the developer's files (the 3 big disc files are packs of them). Developer names of the packed files:
- RANMA.STS movies: m00 BUMPER (Rumic Soft logo), m01 DEMO (opening), m02 ED_AKA, m03 ED_GEN, m04 ED_HAP,
  m05 ED_KUM, m06 ED_KUN, m07 ED_RAN, m08 ED_RYO, m09 ED_SHA (one ending per fighter), m10 HACHIBU, m11 STAFF,
  m12 STORYOP, m13 TITLE.
- RANMA.XAS groups (start sector inside RANMA.XAS): AK_A 0, AK_B 5208, BGM01 14376, BGM02 29600, GM_A 43680,
  GM_B 46896, HA_A 58808, HA_B 61944, KM_A 75744, KM_B 79576, KN_A 90888, KN_B 94928, OPENING 109600,
  RG_A 121520, RG_B 124672, RM_A 136144, RM_B 139176, RUSUDEN 148832 (answering-machine gags), SP_A 150256,
  SP_B 153856. AK = Akane, GM = Genma, HA = Happosai, KM = Kumon, KN = Kuno, RG = Ryoga, RM = Ranma,
  SP = Shampoo: one voiced story route per fighter. Each group = 8 channels of clips.
- The 5th word points at the group's clip table ($8005FA30.., 8 x 32-bit = channels 0-7): the last sector of
  that channel's clip, relative to the group start (0 = no clip). So a voice clip = (group, channel); matches
  tools/xaclips.py's cuts (e.g. AK_A ch0 = c0_000, sectors 0-5200).
- Voice play: $800353C0(a0 = LBA from $80034FBC, a1 = channel, a2 = clip end sector) then $80035454 (start).
  Callers: $8009CDEC (file $113 = 275 = RUSUDEN, channel from byte table $800A11A0), $800AFB30 ((file, channel)
  halfword pairs at $800C296C), $800BE5D0 (story event script interpreter: pointer $800C52E4, reads file and
  channel halfwords). Subtitle hook = $800353C0 (key = LBA + channel), as Tatsunoko Fight's voicesubs.py. BEND2.BIN / SYSTEM.BIN rows point into RANMA.BNS (lba 43342 / 43544 area: to check).

## Game flow (PCSX-Redux --bios us)
- Boot: Sony/PS logos, m00 Rumic Soft, m13, title (らんま logo, two Japanese copyright lines). The title menu
  cycles by itself, then an attract-mode demo fight starts (~5 s idle). Any button stops the cycling.
- Pad: START = confirm on title, DOWN = next mode (STORY, VS, BATTLE, OPTION), CROSS = back.
  Character select: CIRCLE = pick. All menus are English: OPTION MODE (CPU LEVEL, No OF FIGHTS TO WIN ...,
  KEY CONFIGURATION, WIN-LOSS RECORDS, MEMORY CARD, EXIT), character select names, VS screen, fight HUD,
  ROUND/FIGHT/KO/YOU LOSE, CONTINUE? YES NO.
- Story Mode: memory-card check (Japanese message メモリーカードチェック中 from the program) -> STORY MODE / LOAD
  YES NO -> movie m12 -> character select. Story dialogue between fights is voice only (RANMA.XAS).
- Roster (select screen order): Ranma, Akane, Happosai, Kuno / Ryu Kumon, Genma, Shampoo, Ryoga
  (+ Rouge = boss, story). 
- States: captures/nav1/title.sstate (title), captures/story/story.sstate (in m12),
  captures/battle/battle.sstate (character select), captures/fight1/fight.sstate (VS screen loading).

## Japanese to translate (survey 2026-12-11)
1. Voice: ~120 story dialogue clips in RANMA.XAS (pre/post-fight talk, answering-machine gags), no text
   on screen -> voice subtitles. The ~90 s clips are music.
2. Movies: speech in m01-m10, m12 (to transcribe); m11 staff roll (Japanese text in the video).
3. Program Shift-JIS text (work/sjis_prog.txt, 78 runs): memory-card messages ($75AC8-$75DF8, shown),
   "Story mode has never been saved..." message, a Japanese debug/"Deluxe option" menu ($1D84-$23A0,
   probably unused), debug viewer strings. Font: the program prints Shift-JIS ("bad sjis code" string).
4. Pictures: title logo らんま1/2 and the copyright lines (title screen). Win screens not seen yet.
Story term to settle: the treasure 鬼の秘宝 is called something that sounds like 信号機 "traffic light"
  (the cast jokes "red means stop..."); the exact name needs checking.

## Findings 2026-12-11/12 (subtitles, title, memory card)
- Start-up code ($800138DC) zeroes $80061488-$800794E4 (the "empty" memory = zero-initialised variables; all
  zero in the program file); heap from $800794E4 up. Our patch makes that loop stop at $80066200 and keeps code
  and text in $80066200-$80076C00 (blocks listed in tools/voicesubs.py, unused in every memory snapshot).
- Movie player: set-up jal $80090560 at $80090080 (a2 = movie entry, 40 bytes each, table $800A021C, order of
  the file list $800A0864: BUMPER TITLE HACHIBU ED_RAN ED_AKA ED_RYO ED_GEN ED_SHA ED_KUM ED_KUN ED_HAP STORYOP
  DEMO STAFF). Each decoded 16x240 24-bit strip goes to video memory by LoadImage at $80090634 (callback
  $800905DC); strip RECT x is in 16-bit units (x*2/3 = pixel).
- Controller: pad read routine $8002F670 (a0 = port), BIOS buffers $80074A50 / $80074A94 (status, 0x41, buttons).
- Title copyright lines: TIM in RANMA.BNS at 0x2BCE6A8 (256x64 4-bit, image at video memory 640,256, CLUT 16,496);
  four 256x16 rows drawn as two screen lines (y 194 from x 60, y 210 from x 76, second halves at +256).
- Memory-card messages: Shift-JIS strings $800850C8-$80085610, drawn by $80031C04 two bytes a character through
  the BIOS kanji ROM (Krom2RawAdd $8001C21C): full-width letters only, same length.

## Findings 2026-12-12 (day): story runs, signboards, EXTRA VOICE
- Fight: health 1P $800C7A5C, 2P $800C7A5E (u16, 0-192; lagging "red bar" copies at +4); fight clock $800C95B0.
  Auto-player in tools/redux/drive.lua (`auto` step) uses them (test only).
- Island map: CIRCLE = go to the selected stop; RIGHT/LEFT turn to another stop (wait ~2 s before CIRCLE);
  UP/DOWN + CIRCLE went to a signboard. Signboards stay until a button press.
- Signboards: 25 TIMs in RANMA.BNS (4-bit, 512x240 overlay at video memory 768,0, palette 0,496), found by the
  image block header 0C F0 00 00 00 03 00 00 80 00 F0 00 (tools/signs.py). Not found by timscan.
- EXTRA VOICE menu (answering-machine messages, RUSUDEN via $8009CDEC) draws with $8001C28C (walks the ordering
  table, sends each primitive with $8001D8A0) instead of DrawOTag: hooked as DOTE in tools/voicesubs.py.
- Movie entries ($800A021C, 40 bytes) get the movie's disc position filled in at boot (word 2): to play movie X in
  another slot copy the entry from memory, not from the program file.
- After the final fight (Happosai run) the game returns to the title; no ending movie was seen in the auto-runs.
- Shampoo's ending movie (ED_SHA) shows a stall sign 的当てゲーム 1回100円 (picture text in the movie).
