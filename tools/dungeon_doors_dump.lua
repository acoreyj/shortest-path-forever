-- spf-1456: where the client puts every dungeon and raid door, run in game by the in-game check. One line per door on
-- each zone map: "E <zone uiMap> <journal instance> <instance map> <x> <y> <name>", x and y as 0..1 of the zone map.
-- Same lookup as the Adventure Guide's entrance pins (C_EncounterJournal.GetDungeonEntrancesForMap).
local lines, start = {}, debugprofilestop()
for uiMap = 1, 4000 do
	local info = C_Map.GetMapInfo(uiMap)
	if info and info.mapType == Enum.UIMapType.Zone then
		for _, door in ipairs(C_EncounterJournal.GetDungeonEntrancesForMap(uiMap) or {}) do
			local x, y = door.position:GetXY()
			local instanceMap = select(10, EJ_GetInstanceInfo(door.journalInstanceID))
			lines[#lines + 1] = ("E %d %d %s %.4f %.4f %s"):format(
				uiMap,
				door.journalInstanceID,
				tostring(instanceMap),
				x,
				y,
				door.name or "?"
			)
		end
	end
end
lines[#lines + 1] = ("spf1456 dungeon doors done in %.0f ms, %d doors"):format(debugprofilestop() - start, #lines)
return table.concat(lines, "\n")
