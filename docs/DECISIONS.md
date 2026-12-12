# Decisions taken without the user

Decisions made while working unattended, each with how to reverse it. Decisions the user made are in docs/PLAN.md.

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-09 | Emulators, BIOS, ffmpeg, Whisper to be used from ../Space Griffon/tools/ext and ../SubtitleEdit, not copied | as in Tatsunoko Fight / Macross / Yamato | tools/paths.py |
| 2026-12-11 | The oni 真豪鬼 (Shin Gouki, heard as 信号機 "traffic light") is "Signaloni" | user asked for a smart name that sounds like "signal" | script/*.tsv ENGLISH column, GLOSSARY |
| 2026-12-11 | 鬼界ヶ島 = "Kikai Island" in the legend, the place = "Kuno Island"; 八分岩 = "the Hachibu Rock"; 山千拳 = "Yamasen-ken" | names kept close to the Japanese | script/*.tsv, GLOSSARY |
| 2026-12-11 | Subtitle code + text go into memory the start-up code zeroes ($80066200-$80076C00, zero in the program file and unused in every memory snapshot); the start-up zeroing loop is shortened to end at $80066200 (it has nothing to clear there on a fresh boot) | the only free space; the program file has no spare room | tools/voicesubs.py CLEAR_END / CODE / MORE |
| 2026-12-11 | Movie subtitles are painted into each decoded movie strip before it goes to video memory (not drawn on top) | the movie player draws no primitive list we could add to | tools/voicesubs.py MSTART/MSLICE |
| 2026-12-12 | Title: English copyright on the two lines, "Translation by shadwolf-labs" right-aligned on line 2; the らんま logo is kept | copyright picture is the only text that is not the logo; logo = series brand | tools/titlepic.py; drop it from tools/build.py |
| 2026-12-12 | Memory-card messages in full-width English, short wording to fit the Japanese length; the save-file title (BIOS card manager) kept Japanese | the game draws only 2-byte characters; the save title is 17 characters | tools/memcard.py TEXT |
| 2026-12-12 | Staff roll: English as timed caption cards on a black box at the bottom while each section scrolls past (not a full scrolling English roll) | a full scrolling copy would need ~60 KB of memory we do not have | script/staff.tsv |
| 2026-12-12 | (user asked) Title logo: らんま replaced by "RANMA" in big bouncy letters, coloured like the original (red-orange fill, yellow outline, orange rim), next to the original 1/2; drawn by us in Arial Black, in the spirit of the Viz English logo, not a copy of it | user: "Viz entertainment style Ranma English logo" | tools/logopic.py (BOUNCE, BOX, colours); drop it from tools/build.py to restore らんま |
| 2026-12-12 | (user asked) Save-file title now "Ranma 1/2 Battle Renaissance" (full-width, 28 characters): stored in our spare memory at $80076BC0 and the two places that load the title's address point there | the Japanese spot holds only 17 characters | tools/memcard.py save_title / TITLE |
| 2026-12-12 | Island-map signboards (25 secret-move / map signs, found during the story runs) redrawn in English: Georgia Bold letters + the original arrow/button pictures, move names translated literally (no official English names known) | Japanese picture text the player reads | tools/signs.py SIGNS; drop it from tools/build.py |
| 2026-12-12 | Stall sign in Shampoo's ending movie (的当てゲーム 1回100円) captioned "TARGET GAME - 100 YEN A TRY" at the bottom (15.6-18.6 s, line m098 in script/movies.tsv), in capitals so it reads as a sign, not speech; it covers the sign's red price line, which it translates | no room left in the code area for a top-of-screen position; the black box follows the overlap rule | delete row m098 from script/movies.tsv and rebuild |
