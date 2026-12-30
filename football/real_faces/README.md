# The four real faces

Ronaldo, Messi, Haaland and Mbappé, redrawn so you can tell who is who at a glance. Every film, kit and emotion uses these heads. The code is `../code/duel/likeness.py`.

| File | What it shows |
|---|---|
| `before_after.jpg` | The old heads above the new ones, same angle and same shirt |
| `ronaldo.jpg`, `messi.jpg`, `haaland.jpg`, `mbappe.jpg` | One player each: a large portrait, four sides of the head, four moods |
| `angles.jpg` | All four heads turned all the way round |
| `national_kits.jpg` | The four on the pitch in their national kits, front and back |
| `emotions_ronaldo.jpg` and so on | All 58 emotions on each player |

## What makes each one recognisable

| Player | Head | Eyes and brows | Nose and mouth | Hair |
|---|---|---|---|---|
| Ronaldo | Square jaw, lean cheeks | Hazel eyes, thick dark brows that rise outwards | Straight nose, wide smile | Short gelled spikes in front, faded sides |
| Messi | Narrow face, ears that stick out | Small eyes set close together, straight brows | Long nose, small mouth in a full ginger-brown beard | Brown, brushed up and across, short sides |
| Haaland | High round forehead, wide jaw, rosy cheeks | Narrow grey-blue eyes, low brows so fair they almost vanish | Broad nose, full lips, flat toothy smile | Long and blond, combed straight back, tied low with a tail beside the neck |
| Mbappé | Full cheeks, round chin, ears that stick out | Large dark eyes, thick straight brows | Broad round nose, full lips, big smile | Short tight curls, straight hairline, soft fade |

## How the faces were made

- **Haaland and Mbappé** were measured from photos: the outline of the head and the height, width and shape of the eyes, brows, nose and mouth. The drawings were then compared with the photos from the same angle and corrected.
- **Ronaldo and Messi** were drawn from public photo sets ([both players](https://huggingface.co/datasets/pranjal0198/messi-ronaldo-dataset), [Messi](https://huggingface.co/datasets/mj96/subject_lionel_messi)).
- **What to exaggerate** came from artists and guides: [caricatures of famous players](https://drawtoo.com/creating-caricatures-of-famous-football-players/) (Haaland's jaw, Mbappé's smile and cheekbones), [cartoonist Omar Momani](https://thesefootballtimes.co/2018/09/10/omar-momani-talks-cartoons-football-and-inspiration-for-the-gallery/) (Messi's beard), [how to draw Messi](https://easydrawingguides.com/how-to-draw-lionel-messi-easy/), [Ronaldo's hair](https://eathealthy365.com/a-guide-to-the-ronaldo-hairstyle/) and [Mbappé's fade](https://en.ilsole24ore.com/art/real-madrid-mbappe-vinicius-jr-and-bellingham-champions-success-and-role-of-hairstyle-taper-fade-AI90Jnz). These were read as search results that quote the pages, not as whole pages.

The photos are not in this repository.

Haaland has [cut the hair short](https://www.si.com/soccer/erling-haaland-unveils-shocking-new-haircut-for-new-season) since these photos, according to Sports Illustrated. The long hair is kept here, as in the photos.

## Changing a face

Each player is one block of numbers in `REAL` in `likeness.py`, and the comment above it explains what each number does. The eye line is 0 and the chin is -1. After a change, draw the player again:

```bash
.mm/env/bin/python -m duel.likeness card haaland
```

Other commands: `angles`, `kits` and `emotions haaland`. The pictures go to `out/real_faces/`.
