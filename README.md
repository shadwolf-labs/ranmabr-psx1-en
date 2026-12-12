# Ranma 1/2: Battle Renaissance (PlayStation) — English Translation

An English fan translation of *Ranma 1/2: Battle Renaissance* (らんま1/2 バトルルネッサンス, Shogakukan Productions /
Toho, 1996, SLPS-00522) for the Sony PlayStation, by **shadwolf-labs**.

**Current version: 1.0** (12 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The original title screen](screenshots/title_jp.png)
![The translated title screen](screenshots/title_en.png)

![A story scene, subtitled](screenshots/story.png)
![The story intro movie, subtitled](screenshots/movie.png)

![An island-map signboard](screenshots/signboard.png)

## Translated

- The title screen: an English "RANMA" logo, the copyright lines, and a credit line
- English subtitles for all of the spoken story dialogue (the original game shows no text for it): the scenes before
  and after every fight for all eight characters, the final scenes, and the answering-machine messages
  (EXTRA VOICE)
- English subtitles for the movies: the story intro, the demo, all eight endings, and a caption for the stall sign
  in Shampoo's ending
- The staff roll: English caption cards for each section
- The 25 island-map signboards (secret moves with their button inputs, map stops)
- The memory card messages and the save file's name

Songs, fight shouts and called-out move names are not subtitled. The menus were already in English in the original
game. Names use the official English spellings of the Viz manga and anime (Ranma Saotome, Akane Tendo, Ryoga Hibiki,
Tatewaki Kuno, Genma Saotome, Happosai, Shampoo, Ryu Kumon, Rouge).

## Patching

The patch is for Track 1 of the Redump dump of *Ranma 1/2: Battle Renaissance (Japan)*. Apply
`Ranma.1-2.Battle.Renaissance.Japan.Track.1.English.v1.0.xdelta` to
`Ranma 1-2 - Battle Renaissance (Japan) (Track 1).bin` with
[Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or xdelta3. Track 2 (audio) and the `.cue` stay as
they are; keep the patched file's name as it was (or edit the `.cue` to match). The patch refuses a file that is not
the right dump.

Checksums before patching (Redump):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Ranma 1-2 - Battle Renaissance (Japan) (Track 1).bin | 668,591,280 | 98653FFA | c08b1a7027fae6fedeae5d326334471c | 648a4b05ca2d531aeaff68ce1afff5a13be52658 |
| Ranma 1-2 - Battle Renaissance (Japan) (Track 2).bin | 32,104,800 | 9B94EA54 | 65aea234c174ee35fb574d981fe3fc4f | bd1fde88c2b79e3cf8821c969373460d51f3155a |

After patching (English 1.0; Track 2 unchanged):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Ranma 1-2 - Battle Renaissance (Japan) (Track 1).bin | 668,591,280 | 0E0064EC | 862db4f459921b96af1cdad685f41099 | 3f5ecd9eca7e571bcf6dab1e21390084d7e1cf99 |

The patched game is meant to run on a real PlayStation; it was tested in PCSX-Redux and DuckStation.

## Known limitations

- The voices were transcribed with speech recognition and checked by hand; a few unclear words are best guesses.
- The secret-move names on the signboards have no official English names; they are translated literally.
- Some staff-roll name readings are our best guesses.
- Japanese text drawn into the movie pictures is left as it is (the one sign that matters, in Shampoo's ending, is
  captioned).

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow).
No game data is included in this repository. Put the Redump `.bin`/`.cue` in the project folder, extract the disc
with `python -I tools/disc.py extract "Ranma 1-2 - Battle Renaissance (Japan) (Track 1).bin" work/disc`, then
`python -X utf8 tools/build.py disc NAME` writes `test_NAME/`, and `python -X utf8 tools/release.py VERSION` makes
the patch. The English script is in [`script/english/`](script/english/) (English only: the Japanese is the game's
own text). [`NOTES.md`](NOTES.md) describes the game's formats and the techniques used.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: Cabin Condensed (SIL Open Font License, `tools/fonts/LICENSE_CABIN_OFL.txt`) and DejaVu
(`tools/fonts/LICENSE_DEJAVU`); the logo and signboard lettering were drawn with Arial Black and Georgia (Windows
fonts, not included).
*Ranma 1/2: Battle Renaissance* © Rumiko Takahashi / Shogakukan, Kitty, Fuji TV; © 1996 Shogakukan Productions /
Toho. This is an unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.0** (2026-12-12): first release.
