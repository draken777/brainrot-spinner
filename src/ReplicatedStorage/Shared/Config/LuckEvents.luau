--!strict
-- Server-wide luck events: every so often one variant gets more likely for a short time, and
-- the whole map is tinted in its color. One event per colored variant (see Config/Variants).
export type LuckEventDef = {
	variant: string, -- the variant whose chance goes up
	displayName: string,
	multiplier: number, -- that variant's chance is multiplied by this
	tint: Color3, -- the map's color while it runs
}

local list: { LuckEventDef } = {
	{
		variant = "gold",
		displayName = "Gold Rush",
		multiplier = 2,
		tint = Color3.fromRGB(255, 225, 140),
	},
	{
		variant = "emerald",
		displayName = "Emerald Storm",
		multiplier = 2,
		tint = Color3.fromRGB(160, 255, 190),
	},
	{
		variant = "ruby",
		displayName = "Ruby Moon",
		multiplier = 2,
		tint = Color3.fromRGB(255, 160, 175),
	},
	{
		variant = "diamond",
		displayName = "Diamond Frost",
		multiplier = 2,
		tint = Color3.fromRGB(190, 240, 255),
	},
	{
		variant = "galaxy",
		displayName = "Galaxy Night",
		multiplier = 1.5,
		tint = Color3.fromRGB(190, 160, 255),
	},
	{ variant = "rainbow", displayName = "Rainbow", multiplier = 1.5, tint = Color3.new(1, 1, 1) }, -- the client cycles colors
}

local byVariant: { [string]: LuckEventDef } = {}
for _, def in list do
	byVariant[def.variant] = def
end

return {
	list = list,
	byVariant = byVariant,
	DurationSeconds = 120,
	-- Time between the end of one event and the start of the next, picked at random.
	GapSeconds = { min = 6 * 60, max = 12 * 60 },
}
