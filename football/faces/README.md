# Faces and emotions

Every character can use these. How to put them in a film is in the [manual](../MANUAL.md#faces-and-emotions); the code is `../code/duel/faces.py`.

| File | What it shows |
|---|---|
| `emotions.jpg` | All 58 emotions on one player |
| `emotions_cast.jpg` | The same 58, each on a different character |
| `eyes.jpg` | 27 kinds of eyes |
| `mouths.jpg` | 33 mouths; the last seven are for talking |
| `brows.jpg` | 11 brows |
| `marks.jpg` | 24 comic symbols: blush, sweat, tears, anger mark, hearts and so on |
| `change.jpg` | Blinking, talking and changing feeling, frame by frame |
| `faces.mp4` | Four players going through their emotions, 8 seconds, no sound |

Players keep their own look: dot eyes, round eyes, beards, glasses and brow colour stay in every emotion.

## The research behind them

These facts come from search results that quote the pages. The pages themselves could not be opened while this was made, so check them before relying on a detail.

**Eyes**
- Round eyes look young and open, long narrow ones grown-up and serious ([Clip Studio](https://www.clipstudio.net/how-to-draw/archives/162395)). Outer corner up looks strong-willed, outer corner down looks gentle ([Clip Studio](https://www.clipstudio.net/oekaki/archives/151502)). Here: `round`, `narrow`, `upturned`, `droopy`.
- A small iris with white under it looks dangerous ([Sanpaku](https://www.japanesewithanime.com/2020/01/sanpakugan.html)). Here: `three_white`.
- A straight upper lid across the iris looks fed up or doubtful ([Jito-me](https://www.japanesewithanime.com/2020/01/jito-me.html)). Here: `half`, `flat`.
- Eyes with no shine look empty, and all-white eyes mean shock ([Manga iconography](https://en.wikipedia.org/wiki/Manga_iconography)). Here: `dead`, `blank`.
- In Blue Lock, the artist adds detail in the eyes or an aura to make a player look fierce ([interview](https://animecorner.me/interview-blue-lock-creators-muneyuki-kaneshiro-yusuke-nomura/)). Here: `flow`, with fire in the player's own eye colour.

**Mouths**
- The stronger the feeling, the wider the mouth. Inside is darkest, the tongue lighter, the teeth lightest. Bared teeth and fangs are for anger ([Clip Studio Tips](https://tips.clip-studio.com/ja-jp/articles/6752), [teeth and gums](https://www.clipstudio.net/oekaki/archives/162499)).

**Whole emotions**
- Which parts move together follows the study of face muscles: anger pulls the brows down and together and tightens the lips; surprise lifts brows and lids and drops the jaw; sadness lifts the inner brows and lowers the mouth corners ([Facial Action Coding System](https://en.wikipedia.org/wiki/Facial_Action_Coding_System)). A real smile also reaches the eyes and cheeks ([Duchenne smile](https://imotions.com/blog/learning/research-fundamentals/duchenne-smile/)).
- How anime draws them: [12 expressions](https://www.animeoutline.com/12-anime-facial-expressions-chart-drawing-tutorial/) and [male expressions](https://www.animeoutline.com/anime-male-facial-expressions-drawing-tutorial/).

**Symbols**
- Big drop: awkward. Small drops: nervous. Red cross of veins: angry. Lines and blue on the forehead: dread ([Manga iconography](https://en.wikipedia.org/wiki/Manga_iconography), [anger mark](https://www.japanesewithanime.com/2020/03/anger-mark.html), [sweat drop](https://www.japanesewithanime.com/2020/03/small-sweat-drop.html)).

**Timing, at 24 frames a second**
- Eyes stay open for about 3 seconds, shut for about 3 frames, half shut for 1 or 2 frames on either side ([blinking](https://www.dolphin-through.jp/animation-eyes-open-close/)).
- Talking needs few mouths, about 3 frames for each sound ([ASCII](https://ascii.jp/elem/000/004/133/4133077/2/)).
