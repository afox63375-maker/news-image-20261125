[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/afox63375-maker/news-image-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/afox63375-maker/news-image-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

# Wednesday 25 November 2026 — The World in One Day

One 1024×1024 front page that sums up Wednesday 25 November 2026 in a
single image: 38 world stories, every one of them reported — or still
developing — on that Wednesday in at least one time zone.

The page follows the classic newspaper shape: a giant serif dateline, a
red stat strip, a regional count bar, a weather strip for the story
cities, three large illustrated lead stories, ten illustrated mini
cards, a dotted world map with numbered pins, a list of the other 25
stories, and a DATE CHECK box that names the stale news left out on
purpose (the COP31 talks of 22 Nov, the Peru quake of 20 Nov and the
Shenzhen summit of 19 Nov).

## Stories inside

- **Leads:** US tariffs up to 20% hit 14 economies · Shenzhou-24 docks
  at Tiangong, carrying the first foreign astronaut aboard · a Houthi
  strike hits Riyadh's tallest tower.
- **Cards:** the UK energy price cap up 26% to £2,166 · 9 dead, 17
  trapped in a flooded Java gold mine · the Kospi slides 6.2% on AI
  doubts · Dhaka raises the garment wage 36% · Huawei convicted on
  trade secrets · 30 killed in a Cairo ring-road fuel fire · an Israeli
  strike kills a senior Hamas official · RSF drones kill 19 in Blue
  Nile · dropping the Netanyahu bribery case is urged · Poland sets a
  no-fly zone by the Ukraine border.
- **Plus 25 briefs**, from the Colombia hostage rescue in Cartagena to
  the Iraq court putting federal troops at the borders.

Full sourcing for every story lives in [`STORIES.md`](STORIES.md).

## How it is built

- `main.py` renders `entry.png` (1024×1024) with the Python standard
  library only — no Pillow, no external packages. The PNG is encoded by
  hand (zlib + struct) and every letter is drawn from a small 5×7
  bitmap font defined in the file. Every picture, the map and the icons
  are drawn in code — no stock photos, no external assets.

## Run

```sh
python3 main.py            # render entry.png (1024x1024) next to main.py
```

Python 3, standard library only.

## Licence

MIT — see [`LICENSE`](LICENSE).

---

Built for the make.fun bounty
[news-image-20261125](https://make.fun/bounty/news-image-20261125) —
sum up 25 November's world news in one image. Play make.fun yourself:
https://make.fun/r/1hh4a8y6
