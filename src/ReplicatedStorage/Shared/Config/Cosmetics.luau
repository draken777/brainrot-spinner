--!strict
-- Gem cosmetics (Cosmetics panel; CosmeticService on the server). They only change looks: no
-- cash, luck, speed, rolls, odds or game passes, and they have nothing to do with Config/Tags.
-- Adding a cosmetic = adding one entry to `list` with a `trail` or `aura` block that matches its
-- category. Particle textures are Roblox's built-in ones, so nothing needs uploading.
local Rarities = require(script.Parent.Rarities)

export type Category = "trail" | "aura"

-- A ribbon behind the player while they move.
export type TrailLook = {
	colors: { Color3 }, -- spread evenly from the player back to the tail
	width: number, -- studs
	lifetime: number, -- seconds the ribbon lasts (its length)
	glow: number, -- LightEmission, 0 = normal, 1 = glowing
}

-- Particles drifting around the player.
export type AuraLook = {
	colors: { Color3 }, -- over each particle's life
	texture: string,
	size: number, -- studs at its biggest
	rate: number, -- particles per second; keep low (phones cap each emitter at 100)
	lifetime: number, -- seconds
	speed: number, -- studs per second outward
	rise: number, -- upward pull, studs/s² (negative falls)
	offsetY: number, -- where they start, studs above the player's middle
	glow: number, -- LightEmission
}

export type CosmeticDef = {
	id: string,
	displayName: string,
	category: Category,
	gemPrice: number,
	rarity: Rarities.Rarity, -- only a label and color in the shop
	trail: TrailLook?,
	aura: AuraLook?,
}

local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local rgb = Color3.fromRGB

local list: { CosmeticDef } = {
	-- Trails
	{
		id = "bubblegum_ribbon",
		displayName = "Bubblegum Ribbon",
		category = "trail",
		gemPrice = 500,
		rarity = "Common",
		trail = {
			colors = { rgb(255, 130, 200), rgb(255, 200, 230) },
			width = 1.2,
			lifetime = 0.4,
			glow = 0,
		},
	},
	{
		id = "ocean_streak",
		displayName = "Ocean Streak",
		category = "trail",
		gemPrice = 1500,
		rarity = "Rare",
		trail = {
			colors = { rgb(90, 240, 230), rgb(30, 90, 220) },
			width = 1.4,
			lifetime = 0.45,
			glow = 0.2,
		},
	},
	{
		id = "neon_pulse",
		displayName = "Neon Pulse",
		category = "trail",
		gemPrice = 3500,
		rarity = "Epic",
		trail = {
			colors = { rgb(170, 255, 60), rgb(40, 230, 255) },
			width = 1.4,
			lifetime = 0.5,
			glow = 1,
		},
	},
	{
		id = "sunset_blaze",
		displayName = "Sunset Blaze",
		category = "trail",
		gemPrice = 7500,
		rarity = "Legendary",
		trail = {
			colors = { rgb(255, 230, 80), rgb(255, 130, 40), rgb(230, 50, 140) },
			width = 1.6,
			lifetime = 0.55,
			glow = 0.7,
		},
	},
	{
		id = "void_rift",
		displayName = "Void Rift",
		category = "trail",
		gemPrice = 15000,
		rarity = "Mythic",
		trail = {
			colors = { rgb(190, 90, 255), rgb(40, 10, 70) },
			width = 1.8,
			lifetime = 0.6,
			glow = 0.5,
		},
	},
	{
		id = "prism_comet",
		displayName = "Prism Comet",
		category = "trail",
		gemPrice = 25000,
		rarity = "Secret",
		trail = {
			colors = {
				rgb(255, 80, 80),
				rgb(255, 190, 60),
				rgb(250, 255, 90),
				rgb(80, 255, 140),
				rgb(70, 180, 255),
				rgb(190, 100, 255),
			},
			width = 2,
			lifetime = 0.7,
			glow = 1,
		},
	},

	-- Auras
	{
		id = "soft_sparkle",
		displayName = "Soft Sparkle",
		category = "aura",
		gemPrice = 500,
		rarity = "Common",
		aura = {
			colors = { rgb(255, 255, 255), rgb(255, 180, 220) },
			texture = SPARKLE,
			size = 0.4,
			rate = 6,
			lifetime = 1.2,
			speed = 1,
			rise = 1,
			offsetY = 0,
			glow = 0.6,
		},
	},
	{
		id = "frost_flakes",
		displayName = "Frost Flakes",
		category = "aura",
		gemPrice = 1500,
		rarity = "Rare",
		aura = {
			colors = { rgb(220, 245, 255), rgb(120, 200, 255) },
			texture = SPARKLE,
			size = 0.35,
			rate = 8,
			lifetime = 1.6,
			speed = 0.6,
			rise = -1,
			offsetY = 1.5,
			glow = 0.4,
		},
	},
	{
		id = "ember_glow",
		displayName = "Ember Glow",
		category = "aura",
		gemPrice = 3500,
		rarity = "Epic",
		aura = {
			colors = { rgb(255, 220, 90), rgb(255, 100, 30), rgb(160, 30, 20) },
			texture = FIRE,
			size = 0.6,
			rate = 10,
			lifetime = 1,
			speed = 1.5,
			rise = 3,
			offsetY = -1.5,
			glow = 1,
		},
	},
	{
		id = "golden_halo",
		displayName = "Golden Halo",
		category = "aura",
		gemPrice = 7500,
		rarity = "Legendary",
		aura = {
			colors = { rgb(255, 240, 150), rgb(255, 190, 40) },
			texture = SPARKLE,
			size = 0.5,
			rate = 12,
			lifetime = 1.4,
			speed = 0.8,
			rise = 0,
			offsetY = 2.8, -- over the head
			glow = 1,
		},
	},
	{
		id = "shadow_wisps",
		displayName = "Shadow Wisps",
		category = "aura",
		gemPrice = 15000,
		rarity = "Mythic",
		aura = {
			colors = { rgb(150, 70, 230), rgb(40, 20, 70) },
			texture = SMOKE,
			size = 1,
			rate = 8,
			lifetime = 1.8,
			speed = 1,
			rise = 1.5,
			offsetY = -1,
			glow = 0.3,
		},
	},
	{
		id = "starfall",
		displayName = "Starfall",
		category = "aura",
		gemPrice = 25000,
		rarity = "Secret",
		aura = {
			colors = { rgb(255, 255, 255), rgb(255, 240, 140), rgb(120, 240, 255) },
			texture = SPARKLE,
			size = 0.5,
			rate = 16,
			lifetime = 1.5,
			speed = 0.5,
			rise = -4,
			offsetY = 4,
			glow = 1,
		},
	},
}

local CATEGORIES: { Category } = { "trail", "aura" }

local byId: { [string]: CosmeticDef } = {}
for _, def in list do
	assert(byId[def.id] == nil, `Duplicate cosmetic id {def.id}`)
	assert(table.find(CATEGORIES, def.category), `Cosmetic {def.id} has unknown category`)
	assert(
		(def.category == "trail") == (def.trail ~= nil)
			and (def.category == "aura") == (def.aura ~= nil),
		`Cosmetic {def.id} needs exactly the {def.category} block`
	)
	assert(Rarities[def.rarity], `Cosmetic {def.id} has unknown rarity {def.rarity}`)
	assert(def.gemPrice > 0 and def.gemPrice == math.floor(def.gemPrice), `Cosmetic {def.id} price`)
	byId[def.id] = def
end

-- The colors spread evenly into a ColorSequence (used by both the effects and the shop preview).
local function sequence(colors: { Color3 }): ColorSequence
	if #colors == 1 then
		return ColorSequence.new(colors[1])
	end
	local points = {}
	for i, color in colors do
		table.insert(points, ColorSequenceKeypoint.new((i - 1) / (#colors - 1), color))
	end
	return ColorSequence.new(points)
end

return {
	list = list,
	byId = byId,
	CATEGORIES = CATEGORIES,
	sequence = sequence,
}
