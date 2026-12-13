# salt

A roguelike of salt and mutation for the ZX Spectrum 128K, written in
[zf80](https://github.com/vlnn/zf80). This is the first version of the
design: the whole run from the village to the three endings, every
mechanic at its first, plainest size.

![Intro](media/menu.png)
![Gameplay](media/start.png)

```sh
uv sync
uv run zf80 main.zf --machine 128k -o salt.z80
uv run pytest
SALT_LEVEL=2 uv run pytest
uv run python tools/measure.py s 2
uv run --with pillow python tools/shot.py shot.png " 331234HJDDD"
uv run --with pillow python tools/play.py shot.png 3730 DDMHD 0x280
```

## Snapshots

Every push to `main` builds `salt.z80` and `salt.sna` for the 128K at `-Os`
(`.github/workflows/build.yml`). Each run keeps them as an artifact, and the
`latest` pre-release on the Releases page always holds the pair built from the
newest commit. To build them here:

```sh
uv run python tools/build.py main.zf dist/salt s
```

It compiles once and writes both snapshots, byte for byte as `zf80 -o` writes
each; the last argument is the level, `s` or `2`.

## Sight

What you see is worked out by walking a tree of lines made ahead of time
for each reach the rules give. After changing a reach in `rules.zf`, make
the trees again; a test fails until you do:

```sh
uv run python tools/rays.py
```

`shot.py` plays from the title with the keys given; `play.py` skips the
title and birth, starts at a place you name, with the mutations you name as
bits, and prints the status and log rows afterwards.

## Keys

| Keys | Do |
|---|---|
| Q W E, A D, Z X C | step along the eight headings; into a creature strikes it if hostile, swaps places otherwise |
| S | wait a turn |
| G | take the stairs you stand on |
| R | rest out the watch, until something hostile comes into sight |
| T, then a heading | talk: quests, trade, the water ritual |
| F, then a heading | strike whoever is there, friend or not |
| I | the pack: a letter uses or wears an item |
| M | the mutations: a letter uses one, then a heading if it needs one |
| P | the map: zones you have been to, legends you have met, places you have been told of |
| L | the looking cursor: headings move it, the log says what is under it, L or SPACE puts it away |

## Files

Only two files stand at the top: `main.zf`, the top of the game, which
includes the rest, and `rules.zf`, every number there is to tune, which the
tests read too. Everything else is under `game/`, in four folders, each file
including what it uses by its path from where it stands.

| File | Holds | Lives |
|---|---|---|
| `main.zf` | `main`, `live`, `turn`, `dream` | resident |
| `rules.zf` | every number there is to tune | nowhere: constants fold away |
| **`game/land/`** | **the world and how it runs** | |
| `game/land/dice.zf` | chance: fate's seed, and a seed borrowed for building | resident |
| `game/land/world.zf` | zones, bands, tiers, sites, places, headings | resident |
| `game/land/zone.zf` | the awake zone, its terrain, thawing and freezing | resident |
| `game/land/builders.zf` | the terrain of each biome, rooms, stairs | page 0 |
| `game/land/sight.zf` | reach, what you see, whether a creature sees you | page 0 |
| `game/land/rays.zf` | the tree of lines for each reach, made by `tools/rays.py` | page 0 |
| `game/land/time.zf` | the clock, watches, thirst, healing, conditions, sleep | resident |
| **`game/life/`** | **creatures and plants, and what they share with you** | |
| `game/life/kinds.zf` | the table of kinds, 24 rows of 16 bytes | resident |
| `game/life/things.zf` | the 32 awake things, who stands where | resident |
| `game/life/frozen.zf` | the things of every zone not awake | page 7 |
| `game/life/dwellers.zf` | who is in a zone the first time it thaws | page 0 |
| `game/life/minds.zf` | what a creature does with its turn | page 6 |
| `game/life/factions.zf` | standing, who hates whom | page 6 |
| `game/life/fight.zf` | hit, penetrate, wound, die, flame | page 4 |
| `game/life/mutations.zf` | the sixteen, as bits of a kind | resident |
| **`game/you/`** | **what only you have and do** | |
| `game/you/you.zf` | your place, your record, steps, bumps, stairs, commands | resident |
| `game/you/growth.zf` | experience and levels | page 6 |
| `game/you/gear.zf` | pack, wearing, using, gathering | page 4 |
| `game/you/powers.zf` | the mutations that cost MP | page 4 |
| `game/you/quests.zf` | the three quests, legends, trade, the ritual | page 6 |
| **`game/show/`** | **the screen and the keys** | |
| `game/show/view.zf` | the zone on the screen; glyphs in page 1 | resident, page 1 in view |
| `game/show/status.zf` | the two rows of your state | page 3 |
| `game/show/log.zf` | the six message rows and all prose | page 3 |
| `game/show/screens.zf` | questions, the pack, mutations, birth, title, the end | page 3 |
| `game/show/cursor.zf` | the looking cursor | page 3 |
| `game/show/map.zf` | the map of the surface and what it knows | page 3 |
| `game/show/keys.zf` | the keyboard | resident |
| `tests/*_model.py`, `tests/model.py` | the same world in plain Python, which the tests compare with | |

The emulator the tests run in has no ROM, so `tests/font.py` stands in for
the ROM's character set; on a Spectrum the ROM's own letters are used.
