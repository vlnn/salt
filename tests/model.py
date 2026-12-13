"""The world of salt in plain Python, taking none of the Z80's short cuts."""

from dataclasses import dataclass

from rules import RULES, TABLES

CELL = 0x10000

ZONE_WIDTH, ZONE_HEIGHT = 32, 16
ZONE_SIZE = ZONE_WIDTH * ZONE_HEIGHT
WORLD_WIDTH, WORLD_HEIGHT = 16, 8
ACROSS, DOWN = WORLD_WIDTH * ZONE_WIDTH, WORLD_HEIGHT * ZONE_HEIGHT
ZONES_OF_A_STRATUM = 128

SALT, ROCK, BRINE, VINE, WALL, DOOR, RUBBLE, MOSS, STAIRS_DOWN, STAIRS_UP = range(10)
DUNES, MARSH, CANYON, RUINS, CAVE, RIVER, VILLAGE = range(7)
BLOCKING = {ROCK, WALL}
YOURSELF = 16

HEADING_KEYS = "QWEASDZXC"
HEADINGS = range(len(HEADING_KEYS))
NOWHERE = len(HEADING_KEYS)
STRATA = 4
NO_SITE = 255
SITES = 12


def shaken(seed: int) -> int:
    seed ^= (seed << 7) % CELL
    seed ^= seed >> 9
    seed ^= (seed << 8) % CELL
    return seed


@dataclass
class Dice:
    seed: int

    def roll(self, sides: int) -> int:
        self.seed = shaken(self.seed)
        return self.seed % sides

    def one_in(self, n: int) -> bool:
        return self.roll(n) == 0

    def draw(self) -> int:
        self.seed = shaken(self.seed)
        return self.seed >> 8

    def chance(self, share: int) -> bool:
        return self.draw() < share


def seed_of(world_seed: int, zone: int) -> int:
    return (((zone + 1) * 40503) % CELL ^ world_seed) | 1


def stratum(zone: int) -> int:
    return zone // ZONES_OF_A_STRATUM


def surface(zone: int) -> int:
    return zone % ZONES_OF_A_STRATUM


def band(zone: int) -> int:
    return zone % WORLD_WIDTH


def rank(zone: int) -> int:
    return surface(zone) // WORLD_WIDTH


def tier(zone: int) -> int:
    return band(zone) // 4 + stratum(zone)


def biome(world_seed: int, zone: int) -> int:
    if stratum(zone):
        return CAVE
    if zone == RULES["village-zone"]:
        return VILLAGE
    return TABLES["bands"][band(zone)]


def site_rank(world_seed: int, column: int) -> int:
    return seed_of(world_seed, column) >> 8 & (WORLD_HEIGHT - 1)


def site(world_seed: int, zone: int) -> int:
    x, y = band(zone), rank(zone)
    if x < 8:
        return NO_SITE
    if y == site_rank(world_seed, x):
        return x - 8
    if x < 12:
        return NO_SITE
    if y == (site_rank(world_seed, x) + 4) & (WORLD_HEIGHT - 1):
        return x - 4
    return NO_SITE


def stairs_down(world_seed: int, zone: int) -> bool:
    return site(world_seed, zone) != NO_SITE and stratum(zone) < STRATA - 1


def stairs_up(zone: int) -> bool:
    return stratum(zone) > 0


def stairs_spot(world_seed: int, zone: int) -> int:
    seed = seed_of(world_seed, zone)
    return (4 + (seed >> 8 & 7)) * ZONE_WIDTH + 8 + (seed >> 1 & 15)


def spot_at(row: int, column: int) -> int:
    return row * ZONE_WIDTH + column


def dunes(dice: Dice, spot: int) -> int:
    return ROCK if dice.chance(RULES["rock-of-dunes"]) else SALT


def marsh(dice: Dice, spot: int) -> int:
    share = dice.draw()
    if share < RULES["brine-of-marsh"]:
        return BRINE
    if share < RULES["brine-of-marsh"] + RULES["vine-of-marsh"]:
        return VINE
    return SALT


def canyon(dice: Dice, spot: int) -> int:
    share = dice.draw()
    if share < RULES["rock-of-canyon"]:
        return ROCK
    if share < RULES["rock-of-canyon"] + RULES["rubble-of-canyon"]:
        return RUBBLE
    return SALT


def river(dice: Dice, spot: int) -> int:
    share = dice.draw()
    if (spot % ZONE_WIDTH - RULES["river-west"]) % CELL < RULES["river-width"]:
        return SALT if share < RULES["isle-of-river"] else BRINE
    return VINE if share < RULES["vine-of-river"] else SALT


def ruins(dice: Dice, spot: int) -> int:
    return RUBBLE if dice.chance(RULES["rubble-of-ruins"]) else SALT


def village(dice: Dice, spot: int) -> int:
    return VINE if dice.chance(RULES["vine-of-village"]) else SALT


def cave(dice: Dice, spot: int) -> int:
    share = dice.draw()
    if share < RULES["rock-of-caves"]:
        return ROCK
    if share < RULES["rock-of-caves"] + RULES["moss-of-caves"]:
        return MOSS
    return SALT


LAYERS = {DUNES: dunes, MARSH: marsh, CANYON: canyon, RIVER: river, RUINS: ruins, VILLAGE: village, CAVE: cave}
ROOMS = {RUINS: RULES["rooms-of-ruins"], VILLAGE: RULES["rooms-of-village"]}


def on_rim(spot: int) -> bool:
    row, column = divmod(spot, ZONE_WIDTH)
    return row in (0, ZONE_HEIGHT - 1) or column in (0, ZONE_WIDTH - 1)


def raise_room(dice: Dice, terrain: list[int]) -> None:
    left = (dice.draw() & 15) + 2
    top = (dice.draw() & 7) + 1
    width = (dice.draw() & 7) + 5
    height = (dice.draw() & 3) + 3
    for column in range(left, left + width + 1):
        terrain[spot_at(top, column)] = WALL
        terrain[spot_at(top + height, column)] = WALL
    for row in range(top, top + height + 1):
        terrain[spot_at(row, left)] = WALL
        terrain[spot_at(row, left + width)] = WALL
    terrain[spot_at(top + height, left + width // 2)] = DOOR


def dig(terrain: list[int], start: int, end: int) -> None:
    (r1, c1), (r2, c2) = divmod(start, ZONE_WIDTH), divmod(end, ZONE_WIDTH)
    for column in range(min(c1, c2), max(c1, c2) + 1):
        terrain[spot_at(r1, column)] = SALT
    for row in range(min(r1, r2), max(r1, r2) + 1):
        terrain[spot_at(row, c2)] = SALT


def clear_round(terrain: list[int], spot: int) -> None:
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            terrain[spot + dy * ZONE_WIDTH + dx] = SALT


def lay_stairs(world_seed: int, zone: int, terrain: list[int]) -> None:
    down_spot = stairs_spot(world_seed, zone)
    if stairs_up(zone):
        up_spot = stairs_spot(world_seed, zone - ZONES_OF_A_STRATUM)
        if stairs_down(world_seed, zone):
            dig(terrain, up_spot, down_spot)
        clear_round(terrain, up_spot)
        terrain[up_spot] = STAIRS_UP
    if stairs_down(world_seed, zone):
        clear_round(terrain, down_spot)
        terrain[down_spot] = STAIRS_DOWN


def terrains(world_seed: int, zone: int) -> bytes:
    return built(world_seed, zone)[0]


def built(world_seed: int, zone: int) -> tuple[bytes, Dice]:
    dice = Dice(seed_of(world_seed, zone))
    kind = biome(world_seed, zone)
    terrain = [LAYERS[kind](dice, spot) for spot in range(ZONE_SIZE)]
    for _ in range(ROOMS.get(kind, 0)):
        raise_room(dice, terrain)
    if kind == VILLAGE:
        clear_round(terrain, spot_at(ZONE_HEIGHT // 2, ZONE_WIDTH // 2))
    rim = [spot for spot in range(ZONE_SIZE) if on_rim(spot)]
    if stratum(zone):
        for spot in rim:
            terrain[spot] = ROCK
    lay_stairs(world_seed, zone, terrain)
    if not stratum(zone):
        for spot in rim:
            terrain[spot] = SALT
    return bytes(terrain), dice


def place_at(east: int, south: int) -> int:
    return south * ACROSS + east


def east_of(place: int) -> int:
    return place % ACROSS


def south_of(place: int) -> int:
    return place // ACROSS


def zone_of(place: int) -> int:
    return south_of(place) // ZONE_HEIGHT * WORLD_WIDTH + east_of(place) // ZONE_WIDTH


def spot_of(place: int) -> int:
    return south_of(place) % ZONE_HEIGHT * ZONE_WIDTH + east_of(place) % ZONE_WIDTH


def heading_of(key: str) -> int:
    return HEADING_KEYS.index(key) if key in HEADING_KEYS else NOWHERE


def stride(heading: int) -> tuple[int, int]:
    return heading % 3 - 1, heading // 3 - 1


def in_world(east: int, south: int) -> bool:
    return 0 <= east < ACROSS and 0 <= south < DOWN


def is_open(world_seed: int, place: int) -> bool:
    return terrains(world_seed, zone_of(place))[spot_of(place)] not in BLOCKING


def stepped(world_seed: int, place: int, heading: int) -> int:
    dx, dy = stride(heading)
    east, south = east_of(place) + dx, south_of(place) + dy
    if not in_world(east, south):
        return place
    there = place_at(east, south)
    return there if is_open(world_seed, there) else place


def faces(world_seed: int, place: int) -> bytes:
    shown = bytearray(terrains(world_seed, zone_of(place)))
    shown[spot_of(place)] = YOURSELF
    return bytes(shown)
