--!strict
-- Rarity tiers: display color, sort order, and visual effects. Roll odds live in Dice.luau.
export type Rarity = "Common" | "Rare" | "Epic" | "Legendary" | "Mythic" | "Secret" | "Divine"

export type RarityDef = {
	order: number,
	color: Color3,
	glow: boolean,
	particles: number, -- particle rate, 0 for none
	gems: number, -- gems for unlocking a Normal one in the Index (see Config/Variants for colors)
}

local Rarities: { [Rarity]: RarityDef } = {
	Common = {
		order = 1,
		color = Color3.fromRGB(200, 200, 210),
		glow = false,
		particles = 0,
		gems = 1,
	},
	Rare = {
		order = 2,
		color = Color3.fromRGB(80, 160, 255),
		glow = false,
		particles = 0,
		gems = 2,
	},
	Epic = { order = 3, color = Color3.fromRGB(180, 90, 255), glow = true, particles = 3, gems = 4 },
	Legendary = {
		order = 4,
		color = Color3.fromRGB(255, 190, 40),
		glow = true,
		particles = 6,
		gems = 8,
	},
	Mythic = {
		order = 5,
		color = Color3.fromRGB(255, 70, 110),
		glow = true,
		particles = 10,
		gems = 15,
	},
	Secret = {
		order = 6,
		color = Color3.fromRGB(0, 255, 200),
		glow = true,
		particles = 14,
		gems = 30,
	},
	-- Fused characters (Brainrots/Divine), only from Rebirth Dice and character fusion.
	Divine = {
		order = 7,
		color = Color3.fromRGB(255, 235, 130),
		glow = true,
		particles = 20,
		gems = 60,
	},
}

return Rarities
