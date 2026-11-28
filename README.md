# Friday 27 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/akbare12/news-27-b24-numbers/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/akbare12/news-27-b24-numbers/reward.svg)](https://make.fun/bounty/news-image-20261127)

One front page that sums up Friday 27 November 2026: **37 stories, 8 regions**,
drawn as a newspaper front page — giant serif date, a strip of six numbers,
three illustrated heroes, a 3×4 grid of story cards, a dotted world map with
numbered pins, an ALSO list, a DATE CHECK box and a HOW SURE legend.

## The day in numbers

| Number | What it is |
|---:|---|
| 155 | Russian drones fired at Ukraine overnight (83 jet-powered Shaheds) |
| 110 | Drones shot down by Ukrainian air defences |
| 27 | Locations struck across 9 regions |
| €45BN | Extra EU loan for Ukraine, stalled as the summit ends with no deal |
| 66 | Seats needed to govern New Zealand — neither bloc reaches it |
| ~1M | US customers without power after the Thanksgiving storm |

## The three heroes

1. **155 drones in one night** — Russia's overnight drone barrage on Ukraine,
   83 of them jet-powered Shaheds; 110 downed, 27 sites hit.
2. **New Zealand hung 65–65** — the official count (01:00 UTC, 14:00 NZDT)
   leaves both blocs on 65 of 130 seats. No bloc reaches 66, so Opportunity
   (7 seats) decides who governs. Labour wins the party vote but holds
   4 fewer seats.
3. **China stocks jump +4.2%** — the biggest one-day rise in two years.

## How to read it

- **Badges on every story:** OFFICIAL = authority, on the record;
  C = confirmed by 2+ outlets; R = reported by 1 outlet;
  CLAIM = one side, not yet verified. The outlet is named under each deck.
- **DATE CHECK (red box):** stories deliberately left out because they
  happened on another day — Cairo tanker blast (25 Nov), Cartagena hostages
  freed (25 Nov), Australia–Solomon Islands pact (25 Nov), UK energy prices
  +26% (25 Nov), Huawei convicted (24 Nov), Belgium general strike (23 Nov)
  — plus what has *not yet* happened: a New Zealand re-election (only if no
  coalition deal is reached), and the COP31 final vote (talks ended without
  a deal on 22 Nov).
- **Map:** dotted tan world map, bottom right, with numbered pins matching
  the story numbers (Kyiv, Brussels, Wellington, Shanghai, Hormuz, Jazan,
  Gaza, New York, Riga, Tula, Canary Islands, Kinshasa, Ankara).

## Files

- `gen.py` — build-time renderer (Pillow). Draws `entry.png` (1024×1024).
  It asserts the layout as it draws: 36–40 stories, title text largest on
  the page, every card's art at least 40% of the card, a dotted tan map
  (never green schematic), pins inside their cities' coordinate boxes,
  and the output under 1 MiB.
- `main.py` — the entrypoint. Standard library only (`os`, `shutil`); it
  copies `entry.png` into `MAKEFUN_OUTPUT_DIR`. Run it with
  `MAKEFUN_OUTPUT_DIR=out python3 main.py`.
- `entry.png` — the front page itself.

## License

MIT — see `LICENSE`.
