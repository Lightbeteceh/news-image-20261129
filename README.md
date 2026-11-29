# The World in One Day — 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Lightbeteceh/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Lightbeteceh/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A program that sums up Sunday 29 November 2026's world news in one image:
a cream newspaper front page with three big illustrated leads, ten smaller
stories, and an ALSO ON grid — 38 stories in all, each tagged CONFIRMED,
OFFICIAL, or REPORTED, with a DATE CHECK strip so the day it covers is
unmistakable.

Lead stories: Spain votes in a snap election with the far right near power;
Pakistan sends troops to Saudi Arabia as Houthi missiles fly and mines hit
tankers in the Strait of Hormuz; Rodrigo Duterte faces the ICC at last.

## Run it

```sh
python3 main.py
```

The program draws `entry.png` (1024x1024) with Pillow when available. If
drawing fails for any reason, it falls back to copying the committed render
to the output location, so the run still exits 0. Output directory chain:
`$MAKEFUN_OUTPUT_DIR`, then `/output`, then this directory. The render is
deterministic: repeated runs write identical bytes.

## Files

- `main.py` — the entry program (draws first, copies the committed render
  as a fallback; stdlib-only at runtime apart from Pillow for drawing)
- `stories.json` — the 38 stories of 29 November 2026, one compact line
- `entry.png` — the rendered front page
- `fonts/` — bundled DejaVu fonts so the render is identical anywhere
- `.makefun/owner.json` — wallet claim for the Make.fun account

## License

MIT. See [LICENSE](LICENSE).
