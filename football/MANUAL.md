# How to make your own football animation

This manual takes you from an empty computer to a finished video with sound, using the players, moves, celebrations, stadium and sounds in this folder.

![The starter film](manual/starter.jpg)

That is the starter film. The finished video is [`manual/starter.mp4`](manual/starter.mp4).

There are two ways to do it:

- **[Ask Claude](#way-1-ask-claude):** describe the video in your own words. This is how the videos in this folder were made. Best for special effects, new players and longer films.
- **[Do it yourself](#way-2-do-it-yourself):** copy the starter film, change names and numbers, and render it.

---

## Way 1: ask Claude

Open a Claude Code session with this repository on the branch `claude/football-assets`, and send something like this:

> Read `football/MANUAL.md`. Make a 30-second YouTube Short with `duel.studio`: Ubers 19 against Barcha 10, first to two goals. Barcha score first with a free kick, Ubers equalise with a bicycle kick and win with a long shot in the last second. Every scorer celebrates. Show me a preview sheet before you render.

What gives good results:

| Say this | Example |
|---|---|
| Who plays, by team and number | "Bastard Munchen 11 and 50 against Paris X Gen 99" |
| Length and shape | "30 seconds, upright for Shorts" or "60 seconds, wide" |
| What happens, in order | "he beats one defender, shoots, the keeper saves, the rebound goes in" |
| The feeling | "fast and funny", "slow and dramatic, at night" |
| When to stop and show you | "show me a preview sheet first" |

To get something fixed, circle it in a screenshot and send that with one sentence for each circle.

For a **new player**, send a picture of the hairstyle, the number, the team, and the build (slim, medium or muscular). For a **new kit**, send a front picture, and a back picture if you have one.

---

## Way 2: do it yourself

### 1. Install (once)

You need Linux, or Windows with Ubuntu inside it. It was tested on Ubuntu 24.04. A Mac has not been tried.

**Windows only:** open PowerShell as administrator, run this, restart the computer, and open the new "Ubuntu" app. Type every command below in that app.

```powershell
wsl --install -d Ubuntu-24.04
```

Install three small things:

```bash
sudo apt update && sudo apt install -y git curl fonts-inter
```

Download this repository:

```bash
git clone --depth 1 -b claude/football-assets https://github.com/mjneverdie23-cell/RandomIdea
```

Set everything up. This downloads the drawing engine and Python into the folder `football/code/engine` (about 2.5 GB, and this repository is another 1 GB):

```bash
bash RandomIdea/football/code/setup.sh
```

Go into the engine folder. **All commands from here on are typed in this folder:**

```bash
cd RandomIdea/football/code/engine
```

### 2. Make the starter film

Copy the starter, so that your film has its own file:

```bash
cp duel/starter.py duel/my_film.py
```

Make a preview, one picture for every 10 frames:

```bash
.mm/env/bin/python -m duel.my_film look
```

Make the video:

```bash
.mm/env/bin/python -m duel.my_film render
```

Each command prints where it put the result. The video is `out/my_film/my_film.mp4`. On Windows this opens the folder:

```bash
explorer.exe "$(wslpath -w out/my_film)"
```

On a computer with 4 cores the starter (9.5 seconds of film) took about 20 seconds to preview and 1 minute 40 seconds to render. The very first run takes about a minute longer.

### 3. Change it

Open `duel/my_film.py` in a text editor. Start with the names at the top:

```python
HERO   = cast('munchen', 11)
RIVAL  = cast('pxg', 99)
KEEPER = cast('city', 1)
```

Run `look` again after every change. It is quick, and shows mistakes before you spend time on a render.

| Command | What it does |
|---|---|
| `duel.my_film list` | the scenes and how long they are |
| `duel.my_film look` | a preview sheet of the whole film |
| `duel.my_film look goal` | a preview of one scene |
| `duel.my_film still goal 20` | one full-size picture: scene `goal`, frame 20. Good for thumbnails |
| `duel.my_film render` | the whole video with sound |
| `duel.my_film render goal` | draws only that scene again, then joins the video |

Put `.mm/env/bin/python -m` in front of each one. Add the word `tall` at the end for an upright 1080 × 1920 video (Shorts, Reels, TikTok); without it the video is 1920 × 1080. The upright video gets its own folder, `out/my_film_tall/`.

---

## How a film is built

A film is a file with one block for each scene, in the order they are shown. This is a whole film:

```python
from duel.studio import *

HERO = cast('barcha', 7)

@scene(2.5, sounds=[(0, 'running')])          # 2.5 seconds long
def run_up(f):                                # f is the frame: 0, 1, 2 ... 24 for each second
    s = Arena(camera((-14, -6, 1.3), (-14, 0, 1.0)), f)
    runner(s, HERO, f, [(0, -18, 0), (60, -10, 0)], ball=True)
    return s.render()

go()                                          # always the last line
```

1. `@scene(...)` says how long the scene is and which sounds it has.
2. `Arena(camera(...), f)` builds the stadium as the camera sees it.
3. Put in players, balls and goals.
4. `s.render()` draws the picture. Lettering goes on after that.

**Time.** There are 24 frames in a second. Frame 0 is the start of *that scene*, so 2 seconds in is frame 48.

**Places** are in metres, written `(x, y, z)`:

```
        y = +15   far side
   ┌──────────────┬──────────────┐
   │              │              │
 x = -44        x = -22        x = 0      the goal everybody shoots at is x = 0
   │              │              │
   └──────────────┴──────────────┘
        y = -15   near side, where the camera usually stands
```

`z` is the height. The goal is 7.3 m wide and 2.4 m high.

**Something that changes over time** is written with `lerp`: `lerp(f, (0, -20), (48, -12))` is -20 at frame 0, -12 at frame 48, and in between in between. It works for any number, such as a camera position.

---

## What you can use

### Players

```bash
.mm/env/bin/python -m duel.studio players
```

| Write | Numbers |
|---|---|
| `cast('munchen', 11)` | 00 1 2 3 4 5 6 7 8 9 10 11 13 15 16 20 22 23 50 69 76 99 |
| `cast('pxg', 99)` | 1 3 4 6 8 9 10 20 27 29 33 59 77 98 99 |
| `cast('city', 11)` | 1 2 3 4 5 6 7 8 9 11 14 17 20 30 36 44 51 72 |
| `cast('barcha', 10)` | 1 2 3 4 5 6 7 8 9 10 13 16 19 20 22 31 32 33 35 87 |
| `cast('ubers', 19)` | 1 2 4 5 6 8 10 13 17 18 19 21 23 25 50 55 |
| `cast('messi')` | also `ronaldo`, `haaland`, `mbappe`, `keeper_old`, `keeper_young` |
| `cast('manager')` | the manager in black with the golden tie, for any team |

Pictures of everybody are in [`teams/`](teams/), [`characters/`](characters/) and, for the four real players, [`real_faces/`](real_faces/). Write number 00 with quotes: `cast('munchen', '00')`.

Names work too: `cast('ubers', 'Barou')` is the same as `cast('ubers', 13)`. The command above lists every name and position.

Any player can stand in goal, but only the real goalkeepers wear gloves and a goalkeeper kit: `munchen` 1 and 99, `pxg` 1, `city` 1, `barcha` 1, `ubers` 1 and 50.

Write `national_kits()` on its own line under the import, and Ronaldo, Messi, Haaland and Mbappé wear the shirts of their countries.

### Movement

| Write | What happens |
|---|---|
| `runner(s, WHO, f, path)` | runs along the path; slowly = walks; stands still at the end |
| `runner(s, WHO, f, path, ball=True)` | the same, with the ball at the feet |
| `defender(s, WHO, f, path, beaten=26)` | backs away facing the attacker; at frame 26 lunges, misses, turns and chases |
| `slide_tackle(s, WHO, f, 20, (-14, 0))` | runs in and slides; the foot is at that spot at frame 20 |
| `celebrate(s, WHO, f, 'siu', at=(-10, 0))` | runs up and celebrates |
| `s.player(WHO, 'stand', x, y, 0, CAMERA)` | stands in a pose |
| `s.ball((x, y, 0.125), 0)` | a ball on the grass |

A `path` is a list of `(frame, x, y)`. A good sprint is about 7 metres a second: `[(0, -20, 0), (48, -6, 0)]`.

The manager has poses for the side of the pitch: `boss_stand`, `boss_hip` (hand on hip), `boss_point`, `boss_folded` (arms folded), `boss_shout` (both hands up) and `boss_fist`.

Directions: `CAMERA`, `AWAY`, `GOALWARD`, `BACKWARD`.

Celebrations: `siu`, `meditate`, `knee_slide`, `sky`, `arms_folded`. Give them 3 to 3.5 seconds. `siu` runs up with the back to the camera, jumps, turns half way round (180 degrees) and lands facing us. The run starts about 4 metres nearer the camera than `at`, so stand at least 7 metres away. It also jumps high, so point the camera a little higher.

### Faces and emotions

Pictures of everything below are in [`faces/`](faces/). This command prints all the names:

```bash
.mm/env/bin/python -m duel.studio faces
```

**A whole emotion.** Add `mood='laugh'` to `runner`, `defender`, `celebrate` or `s.player`:

| Feeling | `mood=` |
|---|---|
| Basic | `calm` `firm` `smile` `grin` `shout` `rage` `sad` |
| Happy | `happy` `laugh` `tears_of_joy` `excited` `proud` `relieved` `playful` `in_love` `smitten` |
| Sure of themselves | `confident` `smug` `cocky` `determined` `focused` `flow` (burning eyes) `hungry` `evil` |
| Angry | `annoyed` `angry` `furious` `battle_cry` `straining` `cold` `disgusted` |
| Surprised or afraid | `surprised` `shocked` `stunned` `scared` `panic` `nervous` `confused` `awkward` |
| Shy | `embarrassed` `shy` `pouting` |
| Sad or hurt | `disappointed` `teary` `crying` `sobbing` `despair` `empty` `hurt` `knocked_out` |
| Everyday | `bored` `tired` `sleepy` `deadpan` `thinking` `sceptical` `greedy` `winded` |

**Your own mix.** Change any part: `mood='smile', eyes='heart', mouth='cat', brows='worried', marks='blush sweat'`. `look=(1, 0)` turns the eyes to the right of the picture, `(-1, 0)` left, `(0, 1)` up.

**Movement.** `f` is the frame of the scene:

| Write | What happens |
|---|---|
| `blink=blink(f)` | blinks every few seconds. Give two players different rhythms with `blink(f, seed=2)` |
| `talk=talk(f, 'pasu wo dase!', 12)` | says the line from frame 12, three frames for each sound. The vowels are read as in Japanese; without a text the mouth just moves |
| `**feel(f, (0, 'calm'), (20, 'shocked'), (50, 'laugh'))` | goes from one emotion to the next, with the change drawn in between. Blinks by itself. Use it in place of `mood` |

The seven basic moods look a little different once you add one of these, so use the same words for the whole scene. Small symbols such as sweat drops need a close camera. `wide=1` (big shocked eyes) and `shut=1` (closed eyes) from earlier films still work.

### Shots and saves

Describe the shot once, near the top of the file:

```python
SHOT = Shot(HERO, 'free_kick', at=(-18, -3), target=(-2.6, 1.9))
```

- **The move** is one of `long_shot`, `ground_shot`, `air_shot`, `header`, `diving_header`, `bicycle_kick`, `tap_in`, `narrow_angle`, `corner_kick`, `chip`, `free_kick`, `backheel`.
- **`at`** is where the ball is hit. Leave it out and the move uses its own best place.
- **`target`** is where in the goal: first the side (3 = far post, 0 = middle, -3 = near post), then the height (0.14 = along the grass, 2.0 = top corner).
- **`left=True`** uses the left foot.
- **`saved=True`** and the goalkeeper reaches it.

Then use it in as many scenes as you like. `t` counts from the moment the ball is hit, so `t = f - 12` means "it is hit at frame 12":

```python
@scene(1.5, sounds=[(12, 'kick')])
def strike(f):
    t = f - 12
    s = Arena(camera((-17, -8, 1.0), (-18, -3, 1.0), 1.1), f)
    SHOT.player(s, t)
    SHOT.ball(s, t)
    return shake(flash(s.render(), s, SHOT.where(0), t), f, t)

@scene(2, sounds=[(11, 'ball_in_net'), (12, 'crowd_goal_roar')])
def goal(f):
    t = f + SHOT.T - 11                       # it crosses the line at frame 11
    s = Arena(camera((-9.5, 0, 1.2), (0, 0, 1.25), 1.15), f)
    SHOT.goal(s, t)
    SHOT.keeper(s, KEEPER, t)
    SHOT.ball(s, t)
    return title(s.render(), 'GOAL!', f - 14)
```

`SHOT.T` is how many frames the ball needs to reach the goal. Always draw `keeper` before `ball`.

### Camera

`camera(where it stands, what it looks at, zoom)`. These four cover most scenes, for a player at `(x, 0)`:

| Kind | Write |
|---|---|
| From the side | `camera((x + 1, -6, 1.2), (x, 0, 1.0))` |
| Hero, from low down | `camera((x + 1, -4, 0.5), (x, 0, 1.2), 1.2)` |
| Face | `camera((x, -3, 1.6), (x, 0, 1.6), 2)` |
| The goal | `camera((-9.5, 0, 1.2), (0, 0, 1.25), 1.15)` |

To follow a runner, make `x` change with `lerp`, as in the first scene of the starter. Upright pictures show less to the sides: keep players within about 3 metres of each other.

### Lettering and effects

These take the finished picture and give it back, so they go after `s.render()`:

| Write | What you get |
|---|---|
| `im = title(im, 'GOAL!', f - 14)` | big lettering that slams in at frame 14 |
| `im = title(im, 'ROUND 1', f, stay=30)` | the same, gone after 30 frames |
| `im = title(im, 'FACE OFF', f, y=H * 0.82)` | the same, lower down: 0 is the top edge, `H` the bottom |
| `im = scoreboard(im, 'UBERS', 1, 'BARCHA', 0)` | the score |
| `im = shake(im, f, f - 12)` | the camera shakes from frame 12 |
| `im = flash(im, s, (x, y, z), f - 12)` | a burst of light at a place on the pitch |
| `im = speed_lines(im, f)` | speed lines |
| `im = confetti(im, f - 20)` | confetti from frame 20 |

### Sound

Write `(frame, name)` or `(frame, name, loudness)` in the scene. 1 is normal and 0.5 is softer. The names are the files in [`sounds/`](sounds/):

`kick`, `kick_windup`, `ball_flying`, `ball_in_net`, `running`, `jump`, `grass_skid`, `crowd_murmur`, `crowd_goal_roar`, `crowd_siuuu`

Put your own `.wav` files in that folder and use their names in the same way. The murmur of the crowd is added by itself. The last line of the film sets it, and your music:

```python
go(crowd=0.3, music='/home/me/my_song.mp3')
```

---

## Copy-and-paste scenes

**The keeper saves it.** Put the `Shot` line near the top:

```python
SAVE = Shot(RIVAL, 'ground_shot', at=(-14, 1), target=(2.2, 0.14), saved=True)

@scene(2, sounds=[(11, 'grass_skid')])
def saved(f):
    t = f + SAVE.T - 11
    s = Arena(camera((-9.5, 0, 1.2), (0, 0, 1.1), 1.2), f)
    SAVE.goal(s, t)
    SAVE.keeper(s, KEEPER, t)
    SAVE.ball(s, t)
    return title(s.render(), 'SAVED!', f - 14)
```

**A tackle:**

```python
@scene(1.6, sounds=[(0, 'running'), (14, 'grass_skid')])
def tackle(f):
    s = Arena(camera((-15, -6, 1.1), (-15, 0, 0.9), 1.1), f)
    runner(s, HERO, f, [(0, -18.2, 0), (18, -15.1, 0), (38, -13.4, 0.8)], ball=f < 20)
    slide_tackle(s, RIVAL, f, 20, (-14.4, 0))
    if f >= 20:                               # the ball runs away from both of them
        s.ball((lerp(f, (20, -14.4), (38, -15.6)), lerp(f, (20, 0), (38, -2.4)), 0.125), f)
    return s.render()
```

**A face-off:**

```python
@scene(2)
def face_off(f):
    s = Arena(camera((-20, lerp(f, (0, -4.5), (48, -3.6)), 1.5), (-20, 0, 1.45), 1.6), f)
    s.player(HERO, 'stand', -20.6, 0, 0, GOALWARD - 0.5, mood='firm')
    s.player(RIVAL, 'stand', -19.4, 0, 0, BACKWARD + 0.5, mood='rage')
    return title(s.render(), 'FACE OFF', f - 10, y=H * 0.82)
```

**The manager reacts.** Arms folded, then pointing and shouting, then a fist in the air:

```python
@scene(3, sounds=[(50, 'crowd_goal_roar')])
def touchline(f):
    s = Arena(camera((-20, lerp(f, (0, -5.2), (72, -4.4)), 1.3), (-20, 0, 1.15), 1.2), f)
    pose, mood = ('boss_folded', 'firm') if f < 26 else ('boss_point', 'shout') if f < 50 else ('boss_fist', 'grin')
    s.player(cast('manager'), pose, -20, 0, 0, CAMERA - 0.4, mood=mood)
    return s.render()
```

**A reaction, close up.** Calm, then shocked, then the eyes catch fire, while the other player talks:

```python
@scene(4)
def reaction(f):
    s = Arena(camera((-20, lerp(f, (0, -3.6), (96, -3.0)), 1.68), (-20, 0, 1.66), 3), f)
    s.player(HERO, 'stand', -20.4, 0, 0, CAMERA + 0.3, **feel(f, (0, 'calm'), (36, 'shocked'), (66, 'flow')))
    s.player(RIVAL, 'stand', -19.6, 0, 0, CAMERA - 0.3, mood='smug', talk=talk(f, 'kimi ni wa muri da!', 6), blink=blink(f, seed=2))
    return s.render()
```

**The whole team celebrates.** Everybody a little later than the one before:

```python
@scene(3.5, sounds=[(40, 'crowd_siuuu')])
def team_party(f):
    s = Arena(camera((-10, -7.5, 1.1), (-10, 0, 1.3), 1.1), f, jump=1)
    for i, number in enumerate((5, 19, 23)):
        celebrate(s, cast('ubers', number), f - 3 * i, 'siu', at=(-11.6 + 1.6 * i, 0))
    return confetti(s.render(), f - 40)
```

---

## A plan that works

1. Write the story in five or six lines, one line for each scene.
2. Keep scenes short: 1.5 to 3.5 seconds. A 30-second Short is 10 to 15 scenes.
3. Start in the middle of the action. The first second decides whether people keep watching.
4. Change the camera in every scene: side, low, face, goal.
5. `look`, fix, `look` again. Then `render`.
6. Make the thumbnail with `still` from your strongest picture.

## If something goes wrong

| What you see | What to do |
|---|---|
| `No module named duel` or `.mm/env/bin/python: No such file` | You are in the wrong folder. Go to `football/code/engine` |
| `The lettering font is missing` | `sudo apt install -y fonts-inter` |
| `... has no number 12. There are: ...` | Choose one of the numbers it lists |
| `No scene called ...` | Check the spelling with `list` |
| Black pictures, and `5 pictures failed` in the terminal | A mistake in that scene. Look for the line starting with `---`, which names the scene. The last line under it says what is wrong. Fix it, then run only that scene again |
| A player is missing | They are outside the picture. Zoom out, or compare their `x` with the camera's |
| The head is cut off | Raise the second place in `camera` a little, or zoom out |
| `There is no emotion called ...` | Choose one of the names it lists |
| Legs run on the spot, or slide | The path is too slow or too fast. Aim for 7 metres a second |

To get a newer version, run `git pull` in the `RandomIdea` folder and then `setup.sh` again. Your own films stay, as long as they have their own names. `starter.py` is replaced.

**Keep your films safe:** `football/code/engine` is not saved on GitHub. Copy your film file to `football/code/duel/`, and commit it there.

## Going further

- **Change a name or position:** in `roster.py`. The name on the shirt follows.
- **Change a goalkeeper kit's colour:** the colours are at the top of `keeper.py`.
- **Change a shirt number:** in the team file (`munchen.py`, `pxg.py`, `city.py`, `barcha.py`, `ubers.py`), change the first value in the player's `new(...)` line. The hair colours come right after it, and the eye colour after those. Then give the player the same new number in `roster.py`.
- **Film-only effects:** fire, lightning, frost and ghost images are in `match.py`, `short.py`, `short2.py` and `short3.py`. `python -m duel.short2 list` shows the scenes of a finished Short.
- **New poses, hair or kits:** see how `strike.py`, `hair.py` and `bastard_munchen_kit.py` do it, or [ask Claude](#way-1-ask-claude).

## Before you publish

This is unofficial fan art. The drawing engine belongs to [ChetasLua](https://github.com/ChetasLua/noroi-iwai) and has no licence, the team names come from the manga Blue Lock, and Ronaldo, Messi, Haaland and Mbappé are real people. Say that your video is fan-made, and get permission before you earn money with it. Only use music you are allowed to use.
