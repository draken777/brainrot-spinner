--!strict
-- Income, luck and speed upgrades, bought with gems from the Index. They are kept through rebirths.
-- (Pedestal slots open with rebirths instead, see Config/Settings.)
-- Gem price for the next level = baseCost * growth ^ currentLevel.
export type UpgradeDef = {
	id: string,
	displayName: string,
	description: string,
	baseCost: number,
	growth: number,
	maxLevel: number,
	perLevel: number, -- size of the effect per level; see Shared/Economy for how it's used
}

local list: { UpgradeDef } = {
	{
		id = "income",
		displayName = "Income Boost",
		description = "+5% income",
		baseCost = 3,
		growth = 1.2,
		maxLevel = 20,
		perLevel = 0.05,
	},
	{
		id = "luck",
		displayName = "Luck",
		description = "Rarer roll results +5%",
		baseCost = 4,
		growth = 1.3,
		maxLevel = 10,
		perLevel = 0.05,
	},
	{
		id = "walkspeed",
		displayName = "Speedy Shoes",
		description = "+2 walk speed",
		baseCost = 2,
		growth = 1.25,
		maxLevel = 10,
		perLevel = 2,
	},
}

local byId: { [string]: UpgradeDef } = {}
for _, def in list do
	byId[def.id] = def
end

local function costFor(def: UpgradeDef, level: number): number
	return math.floor(def.baseCost * def.growth ^ level)
end

return {
	list = list,
	byId = byId,
	costFor = costFor,
}
