--!strict
-- Pets sold at the Pets stall. The equipped pet follows its owner and gives two boosts: `cash`
-- raises brainrot income and `luck` raises the odds of rarer dice results.
local Brainrots = require(script.Parent.Brainrots)
local Rarities = require(script.Parent.Rarities)

local rgb, v3 = Color3.fromRGB, Vector3.new

export type PetDef = {
	id: string,
	displayName: string,
	rarity: Rarities.Rarity,
	price: number,
	cash: number, -- +0.1 = +10% income
	luck: number, -- +0.1 = +10% luck
	look: Brainrots.Look,
	color: Color3,
}

local list: { PetDef } = {
	{
		id = "pebble_pup",
		displayName = "Pebble Pup",
		rarity = "Common",
		price = 2000000,
		cash = 0.05,
		luck = 0.05,
		color = rgb(170, 170, 180),
		look = {
			body = { shape = "Ball", size = v3(1.4, 1.2, 1.6), color = rgb(170, 170, 180) },
			ears = { color = rgb(120, 120, 130) },
			snout = { color = rgb(60, 60, 60), length = 0.2 },
			legs = { count = 4, length = 0.4, color = rgb(150, 150, 160) },
			tail = rgb(150, 150, 160),
		},
	},
	{
		id = "lucky_ladybug",
		displayName = "Lucky Ladybug",
		rarity = "Rare",
		price = 25000000,
		cash = 0.08,
		luck = 0.08,
		color = rgb(230, 50, 50),
		look = {
			body = { shape = "Ball", size = v3(1.4, 1, 1.6), color = rgb(230, 50, 50) },
			stripes = rgb(30, 30, 30),
			legs = { count = 6, length = 0.3, color = rgb(30, 30, 30) },
			props = { antenna = rgb(30, 30, 30) },
		},
	},
	{
		id = "coin_cat",
		displayName = "Coin Cat",
		rarity = "Epic",
		price = 500000000,
		cash = 0.12,
		luck = 0.12,
		color = rgb(255, 210, 80),
		look = {
			body = {
				shape = "Ball",
				size = v3(1.4, 1.4, 1.4),
				color = rgb(255, 210, 80),
				material = Enum.Material.Metal,
			},
			ears = { color = rgb(255, 190, 60) },
			legs = { count = 4, length = 0.4, color = rgb(255, 190, 60) },
			tail = rgb(255, 190, 60),
		},
	},
	{
		id = "clover_fox",
		displayName = "Clover Fox",
		rarity = "Legendary",
		price = 10000000000,
		cash = 0.18,
		luck = 0.18,
		color = rgb(255, 140, 50),
		look = {
			body = { shape = "Ball", size = v3(1.3, 1.3, 1.8), color = rgb(255, 140, 50) },
			ears = { color = rgb(255, 140, 50), long = true },
			snout = { color = rgb(250, 240, 230), length = 0.4 },
			legs = { count = 4, length = 0.5, color = rgb(80, 50, 40) },
			tail = rgb(250, 240, 230),
			props = { leaves = rgb(60, 190, 80) },
		},
	},
	{
		id = "golden_dragonling",
		displayName = "Golden Dragonling",
		rarity = "Mythic",
		price = 100000000000,
		cash = 0.25,
		luck = 0.25,
		color = rgb(255, 200, 40),
		look = {
			body = {
				shape = "Ball",
				size = v3(1.5, 1.5, 2),
				color = rgb(255, 200, 40),
				material = Enum.Material.Metal,
			},
			snout = { color = rgb(255, 200, 40), length = 0.5 },
			wings = rgb(255, 120, 40),
			legs = { count = 2, length = 0.5, color = rgb(230, 170, 30) },
			tail = rgb(255, 170, 30),
			props = { horns = rgb(255, 250, 230) },
		},
	},
}

local byId: { [string]: PetDef } = {}
for _, def in list do
	byId[def.id] = def
end

return {
	list = list,
	byId = byId,
}
