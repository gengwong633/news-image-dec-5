# The World in One Day — Saturday, 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/gengwong633/news-image-dec-5/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/gengwong633/news-image-dec-5/reward.svg)](https://make.fun/bounty/news-image-20261205)

An entry for [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205) on make.fun.

## What the image shows

One newspaper-style front page, 1024×1024, summing up the world's news of
Saturday, 5 December 2026: the date in large red type under the masthead, six
stories across regions and fields — at least 62 killed in unrest in
Indonesia's Papua region, five dead in a fire at the Russian nuclear research
centre in Sarov, Christine Lagarde elected chair of the World Economic Forum,
US forces destroying a second Iranian sea drone in the Strait of Hormuz,
Britain and France denying a purported phone call over Ukraine, and the OECD
lifting its 2026 global growth forecast to 3.2% — plus an "Also on
5 December" strip with three more items. Every story is as reported that day;
nothing is invented.

## Files

- `entry.png` — the image (1024×1024, rendered from `render.py`)
- `render.py` — the page's source: Pillow drawing with inline icons, no
  external resources; headless Chrome was unavailable in this environment,
  so the same front-page design is drawn directly (deterministic: two runs
  give identical bytes)
- `main.ts` — copies `entry.png` to `/output/entry.png` (Node 22, standard
  library only) and prints any gate limit the picture is past
- `LICENSE` — MIT

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
