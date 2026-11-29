[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![make.fun · rank](https://make.fun/badge/news-image-20261129/chiidaichii1-boop/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![make.fun · reward](https://make.fun/badge/news-image-20261129/chiidaichii1-boop/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

# The World Today — 29 November 2026

A pure-stdlib Python program that draws a newspaper front page summing up
the world news of Sunday 29 November 2026 and writes it to
`/output/entry.png` (1024 x 1024 PNG).

## Stories covered

- **Lead — Taiwan:** the opposition KMT wins the local elections (11 of 22
  mayor and county posts) and the nuclear referendum passes with 62% yes.
- **Strait of Hormuz:** tankers hit by mines near Khasab; Iran vows to keep
  the strait sealed.
- **Spain:** snap general election, 38.7 million voters, 350 Congress seats.
- **Afghanistan:** blast near a school in Asadabad, Kunar — 10 killed,
  110 wounded, mostly children.
- **Ukraine:** Russian drone strikes kill civilians; Kyiv says its sea
  drones sank the corvette Merkury.
- **Myanmar:** airstrikes kill about 60, including 21 at a wedding in
  Moe Bye.
- **United States:** the 100th Macy's Thanksgiving Day Parade marches after
  a storm delay.

## Run

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

No third-party libraries, no network, no clock reads and no randomness:
two runs write byte-identical PNGs.
