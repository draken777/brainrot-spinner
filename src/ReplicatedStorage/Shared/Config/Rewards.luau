--!strict
-- Daily login rewards (a 7-day cycle), playtime gifts and daily quests. Cash rewards are given in
-- seconds of the player's income so they stay useful later.
local Dice = require(script.Parent.Dice)

export type Prize = {
	cashSeconds: number?, -- this many seconds of income (at least MIN_CASH)
	gems: number?,
	rareDice: boolean?, -- a dice a step above what the player can easily buy
	potion: string?, -- potion id, for its normal duration
}

export type QuestDef = {
	id: string,
	displayName: string,
	stat: string, -- progress counter the server increments
	target: number,
	gems: number,
}

export type GiftDef = { minutes: number, prize: Prize }

local MIN_CASH = 500

-- Day 1..7 of a login streak; after day 7 the cycle starts again.
local Daily: { Prize } = {
	{ cashSeconds = 60 },
	{ cashSeconds = 120 },
	{ cashSeconds = 180, gems = 2 },
	{ cashSeconds = 300 },
	{ cashSeconds = 420, gems = 3 },
	{ cashSeconds = 600, gems = 5 },
	{ rareDice = true, gems = 10 },
}

-- Free gifts after this many minutes in one play session.
local Gifts: { GiftDef } = {
	{ minutes = 5, prize = { cashSeconds = 120 } },
	{ minutes = 15, prize = { potion = "luck", gems = 3 } },
	{ minutes = 30, prize = { rareDice = true, gems = 5 } },
}

local Quests: { QuestDef } = {
	{ id = "roll_10", displayName = "Roll 10 times", stat = "rolls", target = 10, gems = 2 },
	{ id = "roll_50", displayName = "Roll 50 times", stat = "rolls", target = 50, gems = 6 },
	{ id = "place_5", displayName = "Place 5 brainrots", stat = "placed", target = 5, gems = 2 },
	{
		id = "collect_10",
		displayName = "Collect cash 10 times",
		stat = "collects",
		target = 10,
		gems = 3,
	},
}

local questById: { [string]: QuestDef } = {}
for _, def in Quests do
	questById[def.id] = def
end

local function today(): number
	return math.floor(os.time() / 86400)
end

-- Which day (1-7) of the cycle a login streak is on.
local function dailyIndex(streak: number): number
	return (math.max(streak, 1) - 1) % #Daily + 1
end

local function cashFor(prize: Prize, incomePerSecond: number): number
	return if prize.cashSeconds
		then math.floor(math.max(MIN_CASH, incomePerSecond * prize.cashSeconds))
		else 0
end

-- The "rare dice" prize: the best dice the player could buy with about 15 minutes of income,
-- one step up. Never below the third dice, and never a Rebirth Dice.
local function rareDiceFor(incomePerSecond: number): Dice.DiceDef
	local shop = {}
	for _, def in Dice.list do
		if not def.rebirth then
			table.insert(shop, def)
		end
	end
	local best = 2
	for i, def in shop do
		if def.price <= incomePerSecond * 900 then
			best = i
		end
	end
	return shop[math.min(#shop, math.max(3, best + 1))]
end

return {
	Daily = Daily,
	Gifts = Gifts,
	Quests = Quests,
	questById = questById,
	today = today,
	dailyIndex = dailyIndex,
	cashFor = cashFor,
	rareDiceFor = rareDiceFor,
}
