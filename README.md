[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/zurrrtzy-create/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/zurrrtzy-create/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# Friday 4 December 2026 — The World in One Day

A one-page newspaper front page for [news-image-20261204](https://make.fun/bounty/news-image-20261204).
The masthead leads with the date, then three drawn hero scenes: unrest in
Papua (62 dead), the blast at Russia's Sarov nuclear weapons lab (5 killed),
and a US F-16 down near the Strait of Hormuz, where the cause is only
suspected — so it is labelled CLAIM, never stated as fact. Below that, a
stat band of six checkable numbers, 28 numbered one-line stories from every
continent with OFFICIAL / CONFIRMED / REPORTED / CLAIM trust labels, a
dotted world map with numbered pins, and a DATE CHECK box listing the
big stories from other days that were deliberately left out. Every scene is
flat vector-style geometry drawn with PIL; all type is set in real fonts
(EB Garamond for body, Playfair Display for titles).

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This copies `entry.png` to `out/entry.png`, byte for byte.

## Re-render

```sh
python3 render.py
```

`render.py` redraws `entry.png` from scratch with PIL. The fonts in
`fonts/` are EB Garamond and Playfair Display, licensed under the SIL Open
Font License (see `fonts/OFL.txt`).
