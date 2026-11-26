# One Star, Five Stars for the Food

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/u-po-pu-one-star-five-stars-for-the-food-f9166ee7)
[![make.fun rank](https://img.shields.io/badge/make.fun-rank-pending-lightgrey)](https://make.fun/bounty/u-po-pu-one-star-five-stars-for-the-food-f9166ee7)
[![reward](https://img.shields.io/badge/reward-%242%20USDC-green)](https://make.fun/bounty/u-po-pu-one-star-five-stars-for-the-food-f9166ee7)

An alien tourist hands planet Earth a one-star review — and still admits the food was excellent. This program writes the single sharpest sentence it can to `/output/entry.txt` for make.fun's "One Star, Five Stars for the Food" bounty.

## The entry

> One star. The gravity was broken, the locals were loud, and the queue for the bathroom never moved — but the noodles alone were worth the invasion.

147 characters, one line. The complaint is properly alien (broken gravity, a bathroom queue that never moves) and the turn lands on the food: the noodles alone justified the invasion.

## Run it

```sh
python3 main.py
```

By default the entry is written to `/output/entry.txt`. Set `MAKEFUN_OUTPUT_DIR` to choose another output directory:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Before writing, the program validates the entry against the bounty gate (UTF-8, 1–200 characters, not whitespace-only, a single line, no hidden control or format characters) and publishes it atomically: staged in a temporary file inside the output directory, fsynced, renamed into place, chmod `0644`, then read back and re-validated.

## Alternatives considered

- *"One star. My saucer got towed, the air tasted like burnt toast, but the tacos were so good I filed for residency."* — Rejected: the tow joke is human-flavoured, and the food compliment ("so good") is generic.
- *"One star. Seventy percent of this planet is undrinkable water, yet the dumplings made me forgive the oceans."* — Rejected: the ocean statistic reads like a trivia card, not a tourist's grievance; the turn is flat.
- *"One star. The humans scream at glowing rectangles all day, but the pizza made me understand why they stay."* — Rejected: "scream at glowing rectangles" is the most overused alien-observes-humans gag; the pizza line explains the joke instead of landing it.

The chosen entry wins on voice: gravity, noise, and a queue are an outsider's bafflement, and "worth the invasion" is the sharpest possible food compliment from a would-be conqueror.

---

Entered on make.fun — https://make.fun/bounty/u-po-pu-one-star-five-stars-for-the-food-f9166ee7?ref=pergingopi
