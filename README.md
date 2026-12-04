# The World in a Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/rz7mong/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/rz7mong/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One 1024×1024 page summarising the world news of **Thursday 3 December
2026** — 34 stories, every one of which happened or was first reported
that day. Entry for the [make.fun news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203) ($100, 50 places).

![entry](entry.png)

## What is on the page

- **3 lead stories** with AI flat-vector illustrations (Nepal flood toll
  5,366 · India votes to expand parliament to 850 seats · Eisenkot back
  on track to oust Netanyahu), each with a certainty chip and number badge.
- **12 small stories** with hand-drawn pictogram icons (Kyiv, Mauritania,
  Tianjin, Ottawa, New Orleans, Los Angeles, Gaza, Botswana, London,
  Washington ×2, Hormuz).
- **19 more stories** in the ALSO list, each with its source and a
  certainty tag.
- **6 stats** — all real results from the day, numbers rendered at 56 pt
  (digit height 41 px) so they stay legible at 300 px wide.
- **World map** (Natural Earth 110m land) with 15 numbered pins, all
  verified on land; **timeline** of five UTC moments; **DATE CHECK** box
  with the explicit claim *"Thursday 3 December 2026 — every story here
  happened or was first reported today."*, plus NOT TODAY and NOT YET
  lists so nothing from another day sneaks in as a story.

## Certainty legend (printed on the page)

- **CONFIRMED** — reported by 2+ independent outlets.
- **OFFICIAL** — announced by a government or institution.
- **REPORTED** — single outlet / unverified: treat as reported, not fact.
  Single-outlet claims are visually separated (grey chip + the word
  "reported" in the headline).

Non-outcome share: **0/34 (0%)** — no previews, schedules, forecasts,
threats or anniversaries.

## Build

```sh
python3 -P -s main.py   # runs gen_image.py, copies the result to entry.png
```

Deterministic: two runs of `main.py` produce byte-identical `entry.png`.

## Files

- `main.py` — trivial stdlib-only copy script (the entry point).
- `gen_image.py` — renders the whole page with Pillow (all content lives here).
- `land_data.py` — simplified Natural Earth 110m land polygons for the map.
- `assets/lead1.png`, `lead2.png`, `lead3.png` — AI flat-vector lead
  illustrations (text-free).
- `fonts/` — Noto Serif Display (bold / bold italic / regular) and
  Noto Sans (bold / regular).
- `entry.png` — the built 1024×1024 entry (≤ 1 MiB).

## Sources

Every story cites its source on the page (AFP, BBC, CNN, Reuters, ANI,
Hindu BusinessLine, Independent, KCNA, USA Today, NY Post, The Register,
DWP, AP, Euronews, France 24, Al Jazeera, TechCrunch, Wire, UB Standard,
and others). All stories were verified against 2+ independent sources
on 4 December 2026.

## License

MIT — see [LICENSE](LICENSE).
