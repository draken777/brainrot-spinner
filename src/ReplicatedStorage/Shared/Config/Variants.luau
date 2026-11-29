--!strict
-- Mutations: colored versions of every brainrot. After a dice picks the brainrot, a second roll
-- picks its mutation: usually Normal, sometimes a rarer color that earns more. Fusing
-- Settings.FusionCount (2) of the same brainrot and mutation gives 1 with the next mutation up
-- (see FusionService). Each mutation earns 2.5x the one before, so a fusion always earns more
-- than the copies that went in.
-- A unit on a base is saved as a key: "id" for Normal (so old saves still work) or "id:variant".
export type VariantDef = {
	id: string,
	displayName: string,
	chance: number, -- percent; Normal gets whatever is left
	multiplier: number, -- income and sell value
	gems: number, -- multiplies the rarity's Index gems
	color: Color3,
	material: Enum.Material?,
	rainbow: boolean?, -- every part a different color instead of one tint
}

local NORMAL = "normal"

local list: { VariantDef } = {
	{
		id = NORMAL,
		displayName = "Normal",
		chance = 0,
		multiplier = 1,
		gems = 1,
		color = Color3.new(1, 1, 1),
	},
	{
		id = "gold",
		displayName = "Gold",
		chance = 4,
		multiplier = 2.5,
		gems = 2,
		color = Color3.fromRGB(255, 205, 40),
	},
	{
		id = "emerald",
		displayName = "Emerald",
		chance = 2,
		multiplier = 6,
		gems = 3,
		color = Color3.fromRGB(40, 210, 110),
		material = Enum.Material.Glass,
	},
	{
		id = "ruby",
		displayName = "Ruby",
		chance = 1.2,
		multiplier = 15,
		gems = 4,
		color = Color3.fromRGB(230, 30, 70),
		material = Enum.Material.Glass,
	},
	{
		id = "diamond",
		displayName = "Diamond",
		chance = 0.7,
		multiplier = 40,
		gems = 5,
		color = Color3.fromRGB(170, 240, 255),
		material = Enum.Material.Glass,
	},
	{
		id = "galaxy",
		displayName = "Galaxy",
		chance = 0.3,
		multiplier = 100,
		gems = 7,
		color = Color3.fromRGB(110, 60, 220),
		material = Enum.Material.Neon,
	},
	{
		id = "rainbow",
		displayName = "Rainbow",
		chance = 0.12,
		multiplier = 250,
		gems = 10,
		color = Color3.fromRGB(255, 120, 200),
		rainbow = true,
	},
}

-- Luck helps mutations less than it helps rarities (square root), and all mutations together
-- never pass this share of rolls, so Normal stays the most common result even with max luck.
local MAX_MUTATED_PERCENT = 45

local byId: { [string]: VariantDef } = {}
for _, def in list do
	byId[def.id] = def
end

local Variants = { NORMAL = NORMAL, list = list, byId = byId }

-- Splits a saved unit key into the brainrot id and variant id.
function Variants.parse(key: string): (string, string)
	local id, variant = string.match(key, "^([%w_]+):([%w_]+)$")
	if id and variant then
		return id, variant
	end
	return key, NORMAL
end

function Variants.key(id: string, variant: string): string
	return if variant == NORMAL then id else `{id}:{variant}`
end

-- The next mutation up, for fusing; nil for the best one.
function Variants.nextOf(variant: string): string?
	for i, def in list do
		if def.id == variant then
			return if list[i + 1] then list[i + 1].id else nil
		end
	end
	return nil
end

-- Each mutation's chance in percent for a roll with this luck. `boosts` multiplies single
-- mutations' chances (luck events). Shown in the dice info, and used by pick.
function Variants.chances(luck: number, boosts: { [string]: number }?): { [string]: number }
	local chances: { [string]: number } = {}
	local total = 0
	for i = 2, #list do
		local def = list[i]
		chances[def.id] = def.chance
			* math.sqrt(math.max(luck, 1))
			* (if boosts then boosts[def.id] or 1 else 1)
		total += chances[def.id]
	end
	local scale = if total > MAX_MUTATED_PERCENT then MAX_MUTATED_PERCENT / total else 1
	for id in chances do
		chances[id] *= scale
	end
	chances[NORMAL] = 100 - math.min(total, MAX_MUTATED_PERCENT)
	return chances
end

-- Picks a mutation for a roll.
function Variants.pick(random: Random, luck: number, boosts: { [string]: number }?): string
	local chances = Variants.chances(luck, boosts)
	local roll = random:NextNumber(0, 100)
	-- Rarest first, so a lucky roll lands on the best mutation it qualifies for.
	for i = #list, 2, -1 do
		local chance = chances[list[i].id]
		if roll < chance then
			return list[i].id
		end
		roll -= chance
	end
	return NORMAL
end

return Variants
