"""Who dwells in a zone, in plain Python."""

import model
from rules import tables_of

ROW_BYTES = 16
KIND_COUNT = 24
TIER, BIOMES, TRAITS, HP, MP, DROPS = 3, 11, 2, 4, 5, 10
PLANT = 4
NOBODY = 255
TRIES = 8

ROWS = tables_of("game/life/kinds.zf")["rows"]
KINDS = [ROWS[at : at + ROW_BYTES] for at in range(0, len(ROWS), ROW_BYTES)]


def fits(world_seed: int, kind: int, zone: int) -> bool:
    if kind >= KIND_COUNT:
        return False
    row = KINDS[kind]
    if not row[BIOMES] >> model.biome(world_seed, zone) & 1:
        return False
    return row[TIER] <= model.tier(zone) < row[TIER] + 3


def kind_for(world_seed: int, dice: model.Dice, zone: int, plants: bool) -> int:
    for _ in range(TRIES):
        kind = dice.draw() & 31
        if fits(world_seed, kind, zone) and bool(KINDS[kind][TRAITS] & PLANT) == plants:
            return kind
    return NOBODY


def spot_for(dice: model.Dice, terrain: bytes, taken: set[int]) -> int:
    for _ in range(TRIES):
        spot = dice.draw() * 2 + (dice.draw() & 1)
        row, column = divmod(spot, model.ZONE_WIDTH)
        inner = 0 < row < model.ZONE_HEIGHT - 1 and 0 < column < model.ZONE_WIDTH - 1
        if terrain[spot] == model.SALT and spot not in taken and inner:
            return spot
    return NOBODY


QUESTS = tables_of("game/you/quests.zf")
KEEPER_PLACE, HEART_PLACE, MIND_PLACE = 73, 130, 159
URN_KEEPER, RUST_DRONE, OLD_MIND = 5, 15, 23


def site_zone(world_seed: int, site: int) -> int:
    if site < 8:
        band = site + 8
        return model.site_rank(world_seed, band) * model.WORLD_WIDTH + band
    band = site + 4
    return ((model.site_rank(world_seed, band) + 4) & 7) * model.WORLD_WIDTH + band


def zone_of(world_seed: int, place: int) -> int:
    if place < 128:
        return place
    return site_zone(world_seed, (place - 128) // 4) + (place & 3) * model.ZONES_OF_A_STRATUM


def placed(world_seed: int, zone: int) -> list[int]:
    kinds = [
        kind
        for kind, place in zip(QUESTS["legend-kinds"], QUESTS["legend-places"])
        if zone_of(world_seed, place) == zone
    ]
    fixed = [(KEEPER_PLACE, URN_KEEPER), (HEART_PLACE, RUST_DRONE), (MIND_PLACE, OLD_MIND)]
    return kinds + [kind for place, kind in fixed if zone_of(world_seed, place) == zone]


def dwellers(world_seed: int, zone: int) -> list[tuple[int, int]]:
    terrain, dice = model.built(world_seed, zone)
    found: list[tuple[int, int]] = []
    for plants in (False, True):
        for _ in range((dice.draw() & 3) + 2):
            kind = kind_for(world_seed, dice, zone, plants)
            spot = spot_for(dice, terrain, {spot for _, spot in found})
            if kind != NOBODY and spot != NOBODY:
                found.append((kind, spot))
    for kind in placed(world_seed, zone):
        spot = spot_for(dice, terrain, {spot for _, spot in found})
        if spot != NOBODY:
            found.append((kind, spot))
    return found
