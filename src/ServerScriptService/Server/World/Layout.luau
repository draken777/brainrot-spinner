--!strict
-- Where things sit on the map. Two rows of 4 bases face each other across two speed escalators
-- that run along X to the market, which stands apart at the -X end.

-- The Fusion Machine, past the far end of the escalators, facing the market across the map.
local FUSION_ORIGIN = CFrame.new(198, 0, 0) * CFrame.Angles(0, -math.pi / 2, 0)

return table.freeze({
	PlotsPerRow = 4,
	PlotSpacingX = 90, -- plots are 64 wide, leaving 26 studs between neighbors
	PlotRowZ = 63, -- plots are 64 deep, so fronts sit at z = ±31, leaving a 21-stud walkway beside the escalators

	-- The market's open side faces +X, toward the bases.
	MarketOrigin = CFrame.new(-250, 0, 0) * CFrame.Angles(0, math.pi / 2, 0),
	FusionOrigin = FUSION_ORIGIN, -- local +Z faces the market
	-- Where the Fusion button drops players: on the glowing pad in front of the machine (local
	-- z = 14; the console's front is at z ~10.3 and nothing solid stands past it), 4 studs up like
	-- the Shop arrival, facing the machine and within its Open prompt's 12-stud reach.
	FusionArrival = FUSION_ORIGIN * CFrame.new(0, 4, 14),
	-- The middle of the three leaderboards; the others stand on either side of it.
	LeaderboardCFrame = CFrame.new(-250, 9, 62) * CFrame.Angles(0, math.pi / 2, 0),
	-- The place's default SpawnLocation is moved here so it doesn't block the escalators.
	LobbySpawnPosition = Vector3.new(-225, 0.5, -30),

	-- The playable area, fenced in by World/BoundaryBuilder. Everything above sits inside it.
	MapMinX = -300,
	MapMaxX = 225,
	MapMinZ = -120,
	MapMaxZ = 120,

	EscalatorStartX = -235, -- shop end
	EscalatorEndX = 172, -- far end of the bases
	EscalatorWidth = 8,
	EscalatorSpeed = 40, -- studs per second
	-- Lane centers in the corridor; direction -1 runs toward the shop, 1 runs back to the bases.
	EscalatorLanes = table.freeze({
		table.freeze({ z = 6, direction = -1, label = "To Shop" }),
		table.freeze({ z = -6, direction = 1, label = "To Bases" }),
	}),
})
