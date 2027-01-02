# Football assets

Anime-style football characters, goal celebrations, 12 ways to score, and finished videos made with them.

**Want to make your own video? Read the [manual](MANUAL.md).** It goes from installing to a finished film, with a starter film to copy.

| Folder | What is inside |
|---|---|
| `characters/` | Character sheets for Ronaldo, Haaland, Mbappé and Messi, a Ronaldo hero picture and a group picture; the manager (skinny, bowl haircut, black glasses, black shirt, golden tie, white belt); plus the original players: Number 11 (sheet, expressions and a shot on the pitch), Numbers 50, 23 and 99, the white-haired Number 11, and a picture of all five |
| `characters/kimmich_and_person_sheet.jpg` | A normal person in an orange hoodie, Kimmich in a red Bayern-style kit, and Haaland in sky blue and in yellow and black. No club badges |
| `real_faces/` | The new faces of Ronaldo, Messi, Haaland and Mbappé: portraits, all angles, 58 emotions each, before and after, and what makes each one recognisable |
| `faces/` | Eyes, mouths, brows, comic symbols and 58 emotions that every character can use, a short clip of them moving, and the research behind them |
| `teams/bastard_munchen/` | The whole Bastard Munchen squad: 22 character sheets named by shirt number, team pictures from the front and back, and a player list |
| `teams/paris_x_gen/` | The Paris X Gen squad: 15 character sheets named by shirt number, team pictures from the front and back, and a player list |
| `teams/manshine_city/` | The Manshine City squad: 18 character sheets named by shirt number, team pictures from the front and back, and a player list |
| `teams/fc_barcha/` | The FC Barcha squad: 20 character sheets named by shirt number, team pictures from the front and back, and a player list |
| `teams/ubers/` | The Ubers squad: 16 character sheets named by shirt number, team pictures from the front and back, and a player list |
| `videos/` | Three finished videos with sound: a 2v2 match (wide) and two upright Shorts, Ronaldo vs Number 11 and Messi vs the white-haired Number 11 |
| `thumbnails/` | Upright thumbnails for the two Shorts, and an upright and a wide one for Old Gen v New Gen |
| `storyboards/` | Old Gen v New Gen: 18 shots with times, action and words on screen |
| `rig_motion/` | The movement of every player in Old Gen v New Gen, as data |
| `kits/national/` | National kits for Ronaldo, Messi, Haaland and Mbappé: a preview and how to use them |
| `kits/bastard_munchen/` | The red and black kit: its prints as vector art, and a preview |
| `celebrations/` | Haaland's meditation, Mbappé's folded arms and Messi's point to the sky as GIF and HD video; Ronaldo's Siuuu as GIF |
| `scoring_moves/clips/` | 12 HD clips, one for each way to score (no sound) |
| `scoring_moves/sprites/` | 12 sprite sheets with transparent backgrounds; `moves.json` gives picture size, speed and the picture where the ball is hit |
| `scoring_moves/` | A poster and one video with all 12 moves |
| `goal_scene/` | An 11.5-second scene with sound: Ronaldo beats a defender, scores and celebrates |
| `sounds/` | Crowd, kick, net, running and other sounds, plus the full sound of the goal scene |
| `MANUAL.md` | How to make your own animation, step by step |
| `code/` | The code that draws the characters and movement. `studio.py` is the simple way to make a film, `starter.py` is a film to copy |

**Number 11** is an original character: slim build, a rounded dark mop of hair and a custom red, black and cream kit. The code is in `code/duel/ace.py`. Number 11 can play every move in the library.

**The other original players:** 50 (muscular, spiky mane) and 23 (slim, ice-blue bob) are in `mates.py`, 99 (medium build, blond and pink mane) is in `nine.py`, and the white-haired Number 11 with black gloves is in `snow.py`.

**Bastard Munchen squad:** 19 more players of medium build are in `munchen.py`; their hair is drawn by `hair.py`. See [`teams/bastard_munchen/`](teams/bastard_munchen/).

**Paris X Gen squad:** 14 more players of medium build in the blue kit are in `pxg.py`; with Number 99 that makes 15. See [`teams/paris_x_gen/`](teams/paris_x_gen/).

**Manshine City squad:** 17 more players of medium build in the teal and blue kit are in `city.py`; with the white-haired Number 11 that makes 18. See [`teams/manshine_city/`](teams/manshine_city/).

**FC Barcha squad:** 20 players of medium build in the red and black hooped kit are in `barcha.py`, with the kit. See [`teams/fc_barcha/`](teams/fc_barcha/).

**Ubers squad:** 16 players of medium build in the black and white cross kit are in `ubers.py`, with the kit. See [`teams/ubers/`](teams/ubers/).

**Names, positions and goalkeepers:** `code/duel/roster.py` lists the name and position of all 91 club players. The name is printed over the number on every shirt. Goalkeepers wear a kit of one colour with the club's crest (`keeper.py`): green for Bastard Munchen, yellow for Paris X Gen, purple for Manshine City, orange for Ubers and pink for FC Barcha.

**Faces** (`code/duel/faces.py`): 27 eyes, 33 mouths, 11 brows, 24 symbols and 58 emotions for every character, plus blinking, talking and changing from one feeling to the next. See [`faces/`](faces/).

**The four real players** (`code/duel/likeness.py`): their heads, hair and faces, drawn to be recognised at a glance. Films load them by themselves. The finished videos, thumbnails, storyboard and scoring clips were made before this, so they still show the older faces. See [`real_faces/`](real_faces/).

**The Siuuu** (`siu_move` in `code/duel/goal.py`): Ronaldo runs away from the camera, jumps, turns half way round (180 degrees, not a full turn) and lands facing us.

**The red and black kit on its own:** `code/duel/bastard_munchen_kit.py` puts it on any character, with any number and name. How to use it is at the top of the file.

**National kits:** `code/duel/national.py` puts Portugal, Argentina, Norway and France on the four stars. See [`kits/national/`](kits/national/).

**Defending** (`code/duel/defend.py`): how defenders and goalkeepers move, such as shuffling back, tackling, diving and getting up again.

**Shooting rules** (`code/duel/strike.py`): the legs open at most 80 degrees, the toes point up after the ball is hit, and the head follows the ball. The ball has black patches. The clips and sprite sheets below were made before these rules, so they still show the red ball and the older kicks.

**The 12 moves:** long shot, ground shot, air shot (volley), header, diving header, bicycle kick, tap-in, narrow angle, corner kick, chip, free kick, backheel.

**Sprite sheets:** 8 columns × 2 rows, 480 × 480 px each, 12 pictures a second. The ball is hit in picture 8, counting from 0.

## Drawing new pictures

The code needs the drawing engine from [ChetasLua/noroi-iwai](https://github.com/ChetasLua/noroi-iwai), which gives the art style. It is not included here, because that project has no licence that allows copying. The setup script downloads it from the original:

```bash
bash football/code/setup.sh
```

```bash
cd football/code/engine
```

```bash
.mm/env/bin/python -m duel.moves sprites header
```

Other commands: `duel.moves render NAME`, `duel.celebrate render haaland`, `duel.players sheet messi`, `duel.likeness card messi`, `duel.ace sheet`, `duel.ace hero`, `duel.snow sheet`, `duel.nine sheet`. The videos are `duel.match`, `duel.short`, `duel.short2` and `duel.short3` (Old Gen v New Gen): `list` shows the scenes and `render` draws them. The thumbnails of the last one are `duel.thumb3 up` and `duel.thumb3 wide`. `duel.kimmich sheet` draws Kimmich, the normal person and Haaland's club kits. `duel.haaland2 look` shows a contact sheet of the looping Haaland Short and `duel.haaland2 render` draws its pictures; `duel.haaland2_sound` mixes its sound, but needs your own voice recording and sound effects. To put a badge on a shirt, save your own picture as `.mm/badges/bayern.png` or `.mm/badges/man_city.png` in the engine folder. The sounds need Node 24 or newer: `node duel/goal.mjs plain`.

**Looping Shorts** (upright, about 30 seconds, the end leads back into the first picture): `duel.haaland2` (run into Haaland), `duel.mbappe1` (faster than the speed limit in Paris; the street is `paris.py`), `duel.ronaldo1` (scoring in the dark, with a Siuuu), `duel.messi1` (why he walks), `duel.napkin` (the napkin with Messi's first promise, where the ink comes alive) and `duel.oneball` (career goals as towers of balls; the goal totals are from 1 January 2027). Each one takes the same words:

| Word | What it does |
|---|---|
| `words` | Prints when each word and each moment comes |
| `look` | A sheet with one picture every two seconds |
| `big 2.0 5.5 9` | Larger pictures at these seconds |
| `render` | Draws the whole film without sound, into `out/NAME/` |

The voice recording is not included. Without it the films use the timing written in the script; with your own voice, put the time of every word in `out/NAME/voice.json` and the pictures follow. The sound needs your own folder with effects (WAV) and your own voice: `SFX=folder VOICE=voice.wav .mm/env/bin/python -m duel.ronaldo1_sound mux`. To make a new film of this kind, start from `looper.py` and `looper_sound.py`.

## Credits

The pictures, clips and sounds here were made with ChetasLua's engine. This is unofficial fan art: it is not made or endorsed by the players, their clubs or their national teams. Some kits carry team names from the manga Blue Lock; this is not made or endorsed by its creators or publisher either.
