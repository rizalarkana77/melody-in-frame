# Melody in Frame — Show Your SYMPHONY Prelude Notes

[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/rizalarkana77/melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/rizalarkana77/melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

Entry for the make.fun competition
`u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2`
("Melody in Frame: Show Your SYMPHONY Prelude Notes", $10 prize pool, free entry).

The entry is one image: a carefully framed presentation of a SYMPHONY
**Your Melody** section — the entrant's eight notes drawn on a treble staff,
each note also spelled out in plain text under the staff so the melody is
legible at a glance, and the **Melody No** (Prelude Pass number) set large
beneath it. The card is presented like a framed sheet-music plate: ivory
card, double gold border, balanced margins, nothing cropped, nothing blurred.

## How it works

- `render.py` draws the card deterministically with PIL (no randomness, no
  network) and writes `entry.png` (1024×1024, ~55 KB — well under the
  competition's 1 MiB / 1024×1024 gate).
- `main.py` is the program the make.fun program/v1 harness runs. It
  validates `entry.png` (PNG magic bytes, exactly 1024×1024, ≤ 1 MiB),
  copies it to `$MAKEFUN_OUTPUT_DIR/entry.png`, and verifies the copy is
  byte-identical by SHA-256. Stdlib only.

## Run it

```bash
python3 render.py                      # (re)build entry.png
python3 main.py                        # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # or any output dir
```

## Make it yours

The melody and Pass number are two constants at the top of `render.py`
(`MELODY`, `MELODY_NO`). Replace them with the eight notes and Melody No
shown on your own Your Melody section at symphony-opus.pages.dev, re-run
`render.py`, and the card is re-framed around your melody.

## About

Topics: `makefun`, `symphony`, `opus`, `melody`, `image`, `python`, `pillow`
