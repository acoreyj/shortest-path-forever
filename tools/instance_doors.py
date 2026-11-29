"""Instance doors that no table gives directly: Forever's new dungeons, the instances left out, and the zone lookup."""

# Forever's new dungeons have no corpse point in Map and no AreaTrigger door: the client places each on a zone map, as
# (instance map: (zone UiMap, x, y as 0..1 of that map)), the spots OpenMap's Forever data (generated from the game's
# tables) lists for the group finder's dungeons. entrances() turns each into world yards with the zone's own
# UiMapAssignment box. WFA-28 waiver: neither database nor any wago table holds these doors.
ZONE_DOORS = {
    2959: (1416, 0.085, 0.593),  # City of Dalaran: Alterac Mountains
    2970: (1434, 0.213, 0.278),  # The Drowned City: Stranglethorn Vale
    2974: (1447, 0.386, 0.332),  # Blackmaw Hold: Azshara
    2994: (1445, 0.753, 0.141),  # Alcaz Prison: Dustwallow Marsh
    2998: (1437, 0.478, 0.562),  # Excavation Site: Wetlands
    2999: (1458, 0.725, 0.114),  # Ruins of Lordaeron: Undercity's Tirisfal side
    3001: (1449, 0.481, 0.061),  # The Shaper's Terrace: Un'Goro Crater
    3039: (2548, 0.375, 0.373),  # Krol'dok Stronghold
    3065: (1455, 0.277, 0.479),  # The Hall of Thanes: Ironforge
}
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


def zone_doors(assignments):
    """ZONE_DOORS in world yards: [instance map] = the door's continent map, x and y, from its zone's own box."""
    doors = {}
    for target, (ui_map, fx, fy) in ZONE_DOORS.items():
        box = next(r for r in assignments if int(r["UiMapID"]) == ui_map and not int(r["WMOGroupID"]))
        min_x, min_y, max_x, max_y = (float(box[f"Region_{i}"]) for i in (0, 1, 3, 4))
        doors[target] = {
            "map": int(box["MapID"]),
            "x": round(max_x - fy * (max_x - min_x), 2),
            "y": round(max_y - fx * (max_y - min_y), 2),
        }
    return doors
