--!strict
-- Timed boosts sold at the Potions stall, in 3 strengths per kind (luck, cash). Each stronger one
-- costs 100x the one below. Buying one again adds more time, up to maxSeconds. Each potion has a
-- stock: a player can buy at most that many per hour. The stock refills every RESTOCK_SECONDS (on
-- the clock) with a random amount between stockMin and stockMax, the same for everyone. When
-- potions of the same kind overlap, the strongest one counts.
export type PotionDef = {
	id: string,
	kind: "luck" | "cash",
	displayName: string,
	description: string,
	price: number,
	multiplier: number,
	seconds: number,
	maxSeconds: number,
	stockMin: number,
	stockMax: number,
	color: Color3,
	image: string, -- flask icon (assets/icons/make_potions.py)
}

local RESTOCK_SECONDS = 60 * 60

local function potion(
	id: string,
	kind: "luck" | "cash",
	multiplier: number,
	price: number,
	stock: { number }, -- { min, max }
	color: Color3,
	image: string
): PotionDef
	local name = if kind == "luck" then "Luck" else "Cash"
	return {
		id = id,
		kind = kind,
		displayName = `{name} Potion x{multiplier}`,
		description = if kind == "luck"
			then `Rarer dice results x{multiplier}`
			else `Brainrot income x{multiplier}`,
		price = price,
		multiplier = multiplier,
		seconds = 5 * 60,
		maxSeconds = 30 * 60,
		stockMin = stock[1],
		stockMax = stock[2],
		color = color,
		image = image,
	}
end

-- "luck" and "cash" keep their old ids (quests give them), now as the x1.25 ones.
local list: { PotionDef } = {
	potion(
		"luck",
		"luck",
		1.25,
		3000,
		{ 7, 9 },
		Color3.fromRGB(120, 220, 130),
		"rbxassetid://119161972789373"
	),
	potion(
		"luck2",
		"luck",
		1.5,
		300000,
		{ 4, 6 },
		Color3.fromRGB(60, 200, 90),
		"rbxassetid://118372777064019"
	),
	potion(
		"luck3",
		"luck",
		1.75,
		30000000,
		{ 1, 3 },
		Color3.fromRGB(20, 160, 60),
		"rbxassetid://115911529291252"
	),
	potion(
		"cash",
		"cash",
		1.25,
		5000,
		{ 7, 9 },
		Color3.fromRGB(255, 220, 120),
		"rbxassetid://114690022142623"
	),
	potion(
		"cash2",
		"cash",
		1.5,
		500000,
		{ 4, 6 },
		Color3.fromRGB(255, 195, 50),
		"rbxassetid://76559814009262"
	),
	potion(
		"cash3",
		"cash",
		1.75,
		50000000,
		{ 1, 3 },
		Color3.fromRGB(240, 150, 20),
		"rbxassetid://116878777606386"
	),
}

local byId: { [string]: PotionDef } = {}
for _, def in list do
	byId[def.id] = def
end

-- Which hour-long stock window `time` (os.time) falls in, and when the next one starts.
local function stockWindow(time: number): (number, number)
	local window = time // RESTOCK_SECONDS
	return window, (window + 1) * RESTOCK_SECONDS
end

-- How many of a potion each player can buy in a stock window: random between stockMin and
-- stockMax, but the same on every server and client (seeded by the window and the potion id).
local function stockFor(def: PotionDef, window: number): number
	local seed = window
	for i = 1, #def.id do
		seed = (seed * 131 + string.byte(def.id, i)) % 2147483647
	end
	local random = Random.new(seed)
	random:NextNumber() -- close seeds give close first numbers; skip it
	return random:NextInteger(def.stockMin, def.stockMax)
end

return {
	list = list,
	byId = byId,
	stockWindow = stockWindow,
	stockFor = stockFor,
}
