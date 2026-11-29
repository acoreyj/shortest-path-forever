"""Paid path records do not make a hidden taxi node a usable flight master."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_transit import LIFT_GUARDS, entrances, hops, lift_guard_factions, location, taxis
from instance_doors import NO_DOOR, ZONE_DOORS, zone_doors


class LiftGuardTest(unittest.TestCase):
    def setUp(self):
        self.templates = {npc: {"Name": name, "Faction": "104"} for npc, name, _, _ in LIFT_GUARDS.values()}
        self.spawns = {guid: {"id": str(npc), "map": str(map_id)} for npc, _, guid, map_id in LIFT_GUARDS.values()}
        self.factions = {104: {"FriendGroup": "4", "EnemyGroup": "2"}}

    def test_each_site_requires_its_exact_witness(self):
        self.assertEqual(set(lift_guard_factions(self.templates, self.spawns, self.factions).values()), {"Horde"})
        for _, _, guid, _ in LIFT_GUARDS.values():
            with self.subTest(guid=guid):
                changed = {key: dict(row) for key, row in self.spawns.items()}
                changed[guid]["id"] = "1"
                with self.assertRaisesRegex(ValueError, "landing guard witness"):
                    lift_guard_factions(self.templates, changed, self.factions)

    def test_side_comes_from_reaction_not_site_name(self):
        self.factions[104] = {"FriendGroup": "2", "EnemyGroup": "4"}
        self.assertEqual(set(lift_guard_factions(self.templates, self.spawns, self.factions).values()), {"Alliance"})
        self.factions[104] = {"FriendGroup": "0", "EnemyGroup": "0"}
        with self.assertRaisesRegex(ValueError, "unambiguous"):
            lift_guard_factions(self.templates, self.spawns, self.factions)


class HopTest(unittest.TestCase):
    def test_a_same_map_teleport_within_reach_is_a_hop(self):
        def trigger(map_id, x):
            return {"ContinentID": str(map_id), "Pos_0": str(x), "Pos_1": "0", "Pos_2": "33.5", "Radius": "7"}

        triggers = {702: trigger(0, 0), 704: trigger(0, 0), 1103: trigger(0, 0), 2: trigger(0, 0), 542: trigger(1, 0)}
        teleports = {
            702: location(0, (20.0, 0.0, 148.6)),  # the Sanctum: one walking place
            704: location(0, (30.5, 0.0, 29.6)),  # beyond one baked link
            1103: location(0, (9000.0, 0.0, 260.0)),  # across the continent: a journey, not a hop
            2: location(36, (0.0, 0.0, 0.0)),  # into an instance
            542: location(1, (10.0, 0.0, 0.0)),  # a named public portal stays a portal
        }
        self.assertEqual(
            hops(triggers, teleports),
            [(702, {"from": location(0, (0.0, 0.0, 33.5)), "radius": 7.0, "to": teleports[702]})],
        )


class TaxiVisibilityTest(unittest.TestCase):
    def test_paid_paths_require_flight_map_flags(self):
        nodes = [
            {
                "ID": node,
                "Flags": 1,
                "ContinentID": 0,
                "Name_lang": name,
                "ConditionID": 0,
                "VisibilityConditionID": 0,
                "MountCreatureID_0": 0,
                "MountCreatureID_1": 541,
                "Pos_0": x,
                "Pos_1": 0,
                "Pos_2": 0,
            }
            for node, name, x in [(3275, "Powderfuse Port", 0), (3276, "Farholde Keep", 100)]
        ]
        paths = [{"ID": 11582, "FromTaxiNode": 3275, "ToTaxiNode": 3276, "Cost": 330}]
        geometry = [
            {
                "PathID": 11582,
                "NodeIndex": i,
                "Flags": 0,
                "ContinentID": 0,
                "Loc_0": x,
                "Loc_1": 0,
                "Loc_2": 0,
            }
            for i, x in enumerate([0, 100])
        ]
        for flags in [0, 4, 1024, 1, 2, 3, 1025]:
            with self.subTest(flags=flags):
                nodes[0]["Flags"] = flags
                generated, connections = taxis(nodes, paths, geometry, {})
                if flags & 3:
                    self.assertEqual(set(generated), {3275, 3276})
                    self.assertEqual([(p["from"], p["to"]) for p in connections], [(3275, 3276)])
                else:
                    self.assertEqual(generated, {})
                    self.assertEqual(connections, [])


class EntranceCoverageTest(unittest.TestCase):
    """Every dungeon or raid map is a door or a listed exception, so a new instance cannot drop out silently."""

    ROW = {"MapName_lang": "New Dungeon", "InstanceType": "1", "CorpseMapID": "-1", "Corpse_0": "0", "Corpse_1": "0"}

    def setUp(self):
        zone = {"WMOGroupID": "0", "MapID": "0", "AreaID": "33", "Region_0": "-100", "Region_1": "0"}
        zone.update({"Region_3": "0", "Region_4": "200"})
        self.assignments = [{**zone, "UiMapID": str(ui)} for ui, _, _ in ZONE_DOORS.values()]
        self.maps = {target: self.ROW for target in (*ZONE_DOORS, *NO_DOOR)}

    def test_an_unlisted_instance_fails_generation(self):
        with self.assertRaises(SystemExit) as caught:
            entrances({}, {}, {**self.maps, 99999: self.ROW}, self.assignments)
        self.assertIn("99999 New Dungeon", str(caught.exception))

    def test_every_forever_dungeon_gets_a_door(self):
        self.assertEqual(set(entrances({}, {}, self.maps, self.assignments)), set(ZONE_DOORS))

    def test_a_zone_fraction_is_world_yards_north_then_west(self):
        # Box x -100..0 (north is 0), y 0..200 (west is 200): 0.085 across is 17 yards east of the west edge, and
        # 0.593 down is 59.3 yards south of the north edge.
        door = zone_doors(self.assignments)[2959]
        self.assertEqual((door["x"], door["y"]), (-59.3, 183.0))


if __name__ == "__main__":
    unittest.main()
