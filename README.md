[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/w04227518-sudo/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/w04227518-sudo/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

# news-image-20261126 — v3

One image summing up Thursday 26 November 2026: 46 verified stories across
9 regions, drawn in code with PIL. Three big stories (Trump calls the GDP
figures "fake", Israeli strikes in Gaza and the Kuwait drone attack, the
Thanksgiving nor'easter), ten illustrated cards in a 5×2 grid — one of them a
data visual on UK net migration falling to 77,000 — a dotted world map with
pins 1–13, a 33-item ALSO list, and a DATE CHECK box holding back four
25 November stories plus three not-yet events.

## Files

- `draw.py` — draws the whole 1024×1024 `entry.png` (Python 3 stdlib + PIL)
- `main.ts` — copies the committed `entry.png` to the output directory
- `entry.png` — the submitted image (≤1 MiB, 1024×1024)

## Run

```sh
python3 draw.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`draw.py` is deterministic: two runs write byte-identical `entry.png`.
