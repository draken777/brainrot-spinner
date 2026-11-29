--!strict
-- Pure game math shared by server and client. No side effects, so the client can preview numbers.
local Brainrots = require(script.Parent.Config.Brainrots)
local Pets = require(script.Parent.Config.Pets)
local Potions = require(script.Parent.Config.Potions)
local Rarities = require(script.Parent.Config.Rarities)
local Rebirth = require(script.Parent.Config.Rebirth)
local Settings = require(script.Parent.Config.Settings)
local Upgrades = require(script.Parent.Config.Upgrades)
local Variants = require(script.Parent.Config.Variants)

export type Stats = {
	placed: { [string]: string }, -- slot number (as a string) -> unit key, see Config/Variants
	upgrades: { [string]: number },
	rebirths: number,
	boosts: { [string]: number }?, -- potion id -> os.time() it wears off
	equippedPet: string?,
	friends: number?, -- Roblox friends in the same server, filled in by FriendService
}

local Economy = {}

local function effect(stats: Stats, upgradeId: string): number
	local def = Upgrades.byId[upgradeId]
	-- Capped, so old saves from before a max level was lowered don't keep the extra levels' effect.
	return math.min(stats.upgrades[upgradeId] or 0, def.maxLevel) * def.perLevel
end

-- The strongest active potion of this kind ("cash" or "luck"), otherwise 1.
local function potion(stats: Stats, kind: string): number
	local best = 1
	local now = os.time()
	for _, def in Potions.list do
		local expires = if stats.boosts then stats.boosts[def.id] or 0 else 0
		if def.kind == kind and expires > now then
			best = math.max(best, def.multiplier)
		end
	end
	return best
end

-- The equipped pet's bonus of the given kind, e.g. 0.3 for +30%.
local function petBonus(stats: Stats, boost: string): number
	local pet = if stats.equippedPet then Pets.byId[stats.equippedPet] else nil
	return if pet then (if boost == "cash" then pet.cash else pet.luck) else 0
end

-- Pedestals the player can use: a few to start, more with every rebirth.
function Economy.slotCount(stats: Stats): number
	return math.min(
		Settings.MaxSlots,
		Settings.StartSlots + Settings.SlotsPerRebirth * stats.rebirths
	)
end

-- The rebirth that opens pedestal number `slot` (0 if it's open from the start).
function Economy.rebirthForSlot(slot: number): number
	return math.max(0, math.ceil((slot - Settings.StartSlots) / Settings.SlotsPerRebirth))
end

-- +10% per friend in the server, up to a cap. Returned as e.g. 0.3 for +30%.
function Economy.friendBonus(stats: Stats): number
	return math.min(stats.friends or 0, Settings.FriendBoostMaxFriends)
		* Settings.FriendBoostPerFriend
end

function Economy.incomeMultiplier(stats: Stats): number
	return Rebirth.multiplierFor(stats.rebirths)
		* (1 + effect(stats, "income"))
		* potion(stats, "cash")
		* (1 + petBonus(stats, "cash"))
		* (1 + Economy.friendBonus(stats))
end

export type Part = { name: string, multiplier: number }

-- What incomeMultiplier is made of, for the multipliers display.
function Economy.cashParts(stats: Stats): { Part }
	return {
		{ name = "Rebirths", multiplier = Rebirth.multiplierFor(stats.rebirths) },
		{ name = "Upgrade", multiplier = 1 + effect(stats, "income") },
		{ name = "Potion", multiplier = potion(stats, "cash") },
		{ name = "Pet", multiplier = 1 + petBonus(stats, "cash") },
		{ name = "Friends", multiplier = 1 + Economy.friendBonus(stats) },
	}
end

-- What luckMultiplier is made of (the Luck Boost pass is added by the caller).
function Economy.luckParts(stats: Stats): { Part }
	return {
		{ name = "Rebirths", multiplier = Rebirth.luckFor(stats.rebirths) },
		{ name = "Upgrade", multiplier = 1 + effect(stats, "luck") },
		{ name = "Potion", multiplier = potion(stats, "luck") },
		{ name = "Pet", multiplier = 1 + petBonus(stats, "luck") },
	}
end

-- The brainrot and variant behind a saved unit key, or nil if the brainrot no longer exists.
function Economy.unit(key: string): (Brainrots.BrainrotDef?, Variants.VariantDef)
	local id, variantId = Variants.parse(key)
	return Brainrots.byId[id], Variants.byId[variantId] or Variants.byId[Variants.NORMAL]
end

-- One unit's income per second before multipliers.
function Economy.unitIncome(key: string): number
	local def, variant = Economy.unit(key)
	return if def then def.incomePerSecond * variant.multiplier else 0
end

-- Gems for unlocking this brainrot-and-color in the Index for the first time.
function Economy.gemsFor(key: string): number
	local def, variant = Economy.unit(key)
	return if def then Rarities[def.rarity].gems * variant.gems else 0
end

-- Income from the brainrots placed on the base, before multipliers.
function Economy.baseIncome(stats: Stats): number
	local total = 0
	for _, key in stats.placed do
		total += Economy.unitIncome(key)
	end
	return total
end

function Economy.incomePerSecond(stats: Stats): number
	return Economy.baseIncome(stats) * Economy.incomeMultiplier(stats)
end

-- Multiplies the chance of every rarity above a roll's most common one.
function Economy.luckMultiplier(stats: Stats): number
	return Rebirth.luckFor(stats.rebirths)
		* (1 + effect(stats, "luck"))
		* potion(stats, "luck")
		* (1 + petBonus(stats, "luck"))
end

function Economy.walkSpeed(stats: Stats): number
	return Settings.BaseWalkSpeed + effect(stats, "walkspeed")
end

-- Whether two trade offers (lists of unit keys) are close enough in income: within
-- Settings.TradeMaxDifference of each other. Also returns both totals.
function Economy.tradeBalanced(mine: { string }, theirs: { string }): (boolean, number, number)
	local a, b = 0, 0
	for _, key in mine do
		a += Economy.unitIncome(key)
	end
	for _, key in theirs do
		b += Economy.unitIncome(key)
	end
	local high, low = math.max(a, b), math.min(a, b)
	return high <= low * (1 + Settings.TradeMaxDifference), a, b
end

function Economy.sellPrice(key: string): number
	local def, variant = Economy.unit(key)
	return if def then math.floor(def.price * variant.multiplier * Settings.SellRefund) else 0
end

return Economy
