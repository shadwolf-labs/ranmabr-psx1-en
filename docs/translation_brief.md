# Translation brief (subtitles)

Game: *Ranma 1/2: Battle Renaissance* (PS1, 1996). Story Mode: Kuno has bought the legendary oni island
(Kikai Island, where Momotaro once hunted oni) and renamed it "Kuno Island"; he invites everyone to hunt "the
Oni's Treasure". A newcomer, Rouge (Viz name; an Indian girl who turns into the demon Asura, very polite,
formal "desu wa" speech, a bit tipsy/airheaded), takes a hostage in each story opening. The treasure is the soul
of a super-oni named 真豪鬼 *Shin Gōki* (a parody of Street Fighter's Akuma, Gōki in Japan) - which sounds like
信号機 *shingōki* "traffic light", hence the running gag "red means stop, yellow means caution, green means go".
The rock sealing it is the Hachibu Rock (八分岩). In the end the oni's soul passes on (成仏) or merges with Rouge.
Each fighter has a story route (files XX_A / XX_B), there are story-opening scenes (OPENING), answering-machine
messages (RUSUDEN: "Hi, it's Ranma, I'm out right now, leave a message!") and 8 ending movies.

## Names (docs/GLOSSARY.md - official Viz spellings, user decision)
Ranma Saotome, Akane Tendo, Ryoga Hibiki, Shampoo, Ukyo Kuonji, Tatewaki Kuno, Genma Saotome (as a panda: "Pop"
/ "panda" / "the old man"), Happosai, Cologne, Ryu Kumon, Rouge, Kasumi, Nabiki, Soun Tendo, P-chan,
Furinkan High School, Saotome School (of Anything-Goes Martial Arts), Jusenkyo.
- 真豪鬼 / 信号機 -> **Signaloni** (user asked for an invented name that sounds like "signal"). Keep the joke:
  "Signaloni? Like a traffic signal? Red means stop, yellow means caution..." / "Not THAT signal!".
  The oni's boast 我が名は真豪鬼。我が豪の拳に敵うものなし -> "My name is Signaloni. None can match my fists!"
  Genma's 真なる豪力を持った鬼で真豪鬼だ -> "An oni of true power: SIGNAL-ONI!" (spell it out).
- 鬼の秘宝 the Oni's Treasure; 八分岩 the Hachibu Rock; 鬼界ヶ島 Kikai Island; 久能アイランド Kuno Island.
- 成仏する -> "pass on" / "rest in peace". 鬼女 (Ranma about Rouge) -> "that demon girl".
- Keep honorific flavour light: さん/くん dropped; 先輩 (Akane about Kuno) -> just "Kuno"; おじさま (Akane to
  Genma) -> "Mr. Saotome"; お師匠様 (Genma to Happosai) -> "Master"; 親父 (Ranma about Genma) -> "Pop".
  Shampoo's broken speech (…ね, 私 = I) -> light broken English ("Shampoo save Ranma!" style), as Viz.
  Ryoga gets lost (jokes about direction). Kuno is pompous ("Akane Tendo, you wish to date me that badly?").

## Speech recognition
The Japanese is machine-transcribed (three models; AGREE < 0.6 = they disagreed). Fix obvious mishearings from
context (names: 朱音/若音 = あかね Akane, 凌駕/リョウガ/ローガ = Ryoga, クノー/苦悩 = Kuno, ランマン/ランバ = Ranma,
蜘蛛に竜 = Kumon Ryu, 八方祭 = Happosai, ゲンマ/けんま = Genma, 信号機 = Signaloni ...). If a line is
nonsense (music/noise, YouTube phrases like ご視聴ありがとう, 次の動画, チャンネル登録), leave ENGLISH empty and put
NOTE "noise". Lines duplicated by overlapping model segments: translate one, NOTE "dup" on the other, ENGLISH
empty. If you had to guess, NOTE "guess: ...".

## Subtitle style
- Natural, lively English in the Viz anime tone; short. Max 2 lines of about 40 characters per subtitle.
- If a recognised line holds several sentences / speakers and is too long, split it into parts separated by
  " | " (each part <= 2 x 40 chars); the tool shares out the time between the parts by length.
- Plain ASCII only (no curly quotes, no accents, no ♪ or ♡): use ' " ... ! ? - .
- No speaker names in front of lines (the voices make it clear), unless needed to avoid confusion.
- Fight shouts / move names called out are not subtitled in fights, but in these story scenes every spoken
  line is subtitled.
