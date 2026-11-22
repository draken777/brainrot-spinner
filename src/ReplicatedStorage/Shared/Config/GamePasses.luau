--!strict
-- Robux game passes, made on the Creator Hub (the game > Monetization > Passes).
-- Owning a pass sets the player attribute "Pass_<id>" on the server (see GamePassService).
export type GamePassDef = {
	id: string,
	displayName: string,
	description: string,
	passId: number,
	color: Color3,
}

local list: { GamePassDef } = {
	{
		id = "autoCollect",
		displayName = "Auto Collect",
		description = "Your brainrots' cash goes straight to you. No need to step on the cash pad.",
		passId = 2055378411,
		color = Color3.fromRGB(70, 200, 110),
	},
	{
		id = "autoSkip",
		displayName = "Auto Skip",
		description = "Skips the rolling animation, so every roll shows its result right away.",
		passId = 2053782450,
		color = Color3.fromRGB(80, 150, 255),
	},
	{
		id = "speed",
		displayName = "Speed Boost",
		description = "Walk faster and roll dice faster.",
		passId = 2052330443,
		color = Color3.fromRGB(255, 170, 40),
	},
	{
		id = "luck",
		displayName = "Luck Boost",
		description = "x1.5 luck on every roll, forever.",
		passId = 2052168436,
		color = Color3.fromRGB(160, 100, 255),
	},
}

local byId: { [string]: GamePassDef } = {}
for _, def in list do
	byId[def.id] = def
end

-- Whether the player owns a pass (works on the server, and on the client for the local player).
local function owns(player: Player, id: string): boolean
	return player:GetAttribute(`Pass_{id}`) == true
end

return {
	list = list,
	byId = byId,
	owns = owns,
	-- What the passes do.
	SpeedWalkBonus = 10,
	SpeedRollSeconds = 2.2, -- seconds between rolls with Speed Boost
	NormalRollSeconds = 3.5,
	SkipRollSeconds = 1.5, -- with Auto Skip there's no animation to wait for
	LuckMultiplier = 1.5,
}
