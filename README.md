# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/vnazt/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/vnazt/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-image newspaper front page summing up the world's news of Sunday 29 November 2026: 46 verified stories across 13 regions — Spain's right wins 186 of 350 seats, the IRGC's Hormuz tanker claim vs the US denial, Zelensky's front-line ceasefire offer, and 43 more — drawn with Python + Pillow from a verified dossier. `frontpage29_v3.py` draws the page (3 heroes, 12 illustrated cards, 31 briefs, a 16-pin world map); `main.py` copies the pre-drawn `entry.png` to the output directory. v3 rebuilds the layout for legibility at ~300 px: 4 cards per row with larger type (was 5 per row), the brief list in 2 columns (was 3), and the filler numbers panel removed.

Bounty: https://make.fun/bounty/news-image-20261129

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
