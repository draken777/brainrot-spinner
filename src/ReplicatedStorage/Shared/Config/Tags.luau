--!strict
-- Tags the game owner can give players with "/tag <tag> <name>" (AdminService). A tag shows in
-- front of the player's chat messages and gives them its game passes (Config/GamePasses) for as
-- long as they have the tag. Adding a tag = adding one entry here.
export type TagDef = {
	id: string,
	displayName: string, -- shown in chat as [VIP]
	color: Color3,
	passes: { string }, -- game pass ids it gives
}

local list: { TagDef } = {
	{
		id = "vip",
		displayName = "VIP",
		color = Color3.fromRGB(255, 215, 60),
		passes = { "autoCollect", "autoSkip", "speed", "luck" }, -- every Robux pass
	},
}

local byId: { [string]: TagDef } = {}
for _, def in list do
	byId[def.id] = def
end

return { list = list, byId = byId }
