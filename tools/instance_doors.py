"""Instance doors that no table gives directly: Forever's new dungeons, the instances left out, and the zone lookup."""

from pathlib import Path

# Forever's new dungeons have no corpse point in Map and no AreaTrigger door. The client places each on a zone map:
# tools/dungeon_doors_dump.lua, run in game, writes every door C_EncounterJournal.GetDungeonEntrancesForMap names, one
# "E <zone uiMap> <journal instance> <instance map> <x> <y> <name>" line each (x and y as 0..1 of that zone map), kept
# in tools/dungeon_doors.txt. entrances() turns each door an instance has no other source for into world yards with
# the zone's own UiMapAssignment box. WFA-28: the client is the only source; neither database nor any wago table holds
# these doors.
DUMP = Path(__file__).resolve().parent / "dungeon_doors.txt"


def parse_dump(text):
    """{instance map: (zone UiMap, x, y)} from the dump's E lines, the first zone map to list an instance; other
    lines are ignored."""
    doors = {}
    for line in text.splitlines():
        if line.startswith("E "):
            _, ui_map, _, instance, x, y, _name = (line.split(None, 6) + [""])[:7]
            doors.setdefault(int(instance), (int(ui_map), float(x), float(y)))
    return doors


# Instance maps with no door on purpose: tests and unused rows, scenarios and zones the group finder does not list
# (its dungeons are LFGDungeons type 0, all in ZONE_DOORS or the corpse points). A new instance in Map that is in
# neither fails the generator instead of vanishing from the dungeon list.
NO_DOOR = {
    13: "Test Dungeon", 29: "CashTest", 44: "Monastery <unused>", 169: "Emerald Dream", 269: "Caverns of Time",
    2720: "The Searing Basin", 2784: "Demon Fall Canyon", 2789: "The Tainted Scar", 2791: "Storm Cliffs",
    2804: "The Crystal Vale", 2806: "Shadow Hold", 2807: "Burning of Andorhal", 2817: "Starfall Barrow Den",
    2832: "Nightmare Grove", 2853: "Deadwind Pass", 2856: "Scarlet Enclave", 2875: "Karazhan Crypts",
    2902: "The Scarab Dais", 2921: "Naxxramas", 3109: "Manor Mistmantle",
}  # fmt: skip


def zones_of(assignments, door):
    """The outdoor zone maps whose UiMapAssignment region holds a door, leaving out the world and continent maps
    (no area) and indoor (WMO) assignments. Zone regions are rectangles and overlap, so a door may sit in several."""
    found = set()
    for row in assignments:
        if int(row["MapID"]) != door["map"] or int(row["WMOGroupID"]) or not int(row["AreaID"]):
            continue
        min_x, min_y, max_x, max_y = (float(row[f"Region_{i}"]) for i in (0, 1, 3, 4))
        if min_x <= door["x"] <= max_x and min_y <= door["y"] <= max_y:
            found.add(int(row["UiMapID"]))
    return sorted(found)


def zone_doors(assignments, dump):
    """The dump's doors in world yards: [instance map] = the door's continent map, x and y, from its zone's own box."""
    doors = {}
    for target, (ui_map, fx, fy) in dump.items():
        box = next(r for r in assignments if int(r["UiMapID"]) == ui_map and not int(r["WMOGroupID"]))
        min_x, min_y, max_x, max_y = (float(box[f"Region_{i}"]) for i in (0, 1, 3, 4))
        doors[target] = {
            "map": int(box["MapID"]),
            "x": round(max_x - fy * (max_x - min_x), 2),
            "y": round(max_y - fx * (max_y - min_y), 2),
        }
    return doors
