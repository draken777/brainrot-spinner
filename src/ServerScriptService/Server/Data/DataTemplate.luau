--!strict
-- Shape of a player's saved data. When it changes, bump VERSION and add a step to MIGRATIONS.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Cosmetics = require(ReplicatedStorage.Shared.Config.Cosmetics)
local Economy = require(ReplicatedStorage.Shared.Economy)
local PlayerSettings = require(ReplicatedStorage.Shared.Config.PlayerSettings)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Tags = require(ReplicatedStorage.Shared.Config.Tags)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)

-- Unit keys are "id" or "id:variant" (see Config/Variants).
export type PlayerData = {
	version: number,
	cash: number,
	uncollected: number, -- all cash waiting on the base's cash pads (the pads below, plus any from old saves)
	padCash: { [string]: number }, -- slot number (as a string) -> cash waiting on that pedestal's pad
	gems: number,
	placed: { [string]: string }, -- slot number (as a string) -> unit key on that pedestal
	inventory: { string }, -- unit keys the player owns but hasn't placed
	upgrades: { [string]: number }, -- upgrade id -> level
	rebirths: number,
	playtime: number, -- seconds
	totalEarned: number,
	lastOnline: number, -- os.time() of the last save, 0 if never saved
	seen: { [string]: boolean }, -- brainrot ids the player has rolled
	ownedEver: { [string]: boolean }, -- unit keys ever owned; each one paid its Index gems once
	daily: { lastDay: number, streak: number },
	quests: { day: number, progress: { [string]: number }, claimed: { [string]: boolean } },
	dice: { [string]: number }, -- dice id -> how many the player holds
	boosts: { [string]: number }, -- potion id -> os.time() it wears off
	potions: { [string]: number }, -- potion id -> how many the player holds (bought, not used yet)
	pets: { [string]: boolean }, -- pets owned
	equippedPet: string?,
	freeDiceAt: number, -- os.time() of the last free starter dice, so it can't be farmed
	giftedPasses: { [string]: boolean }, -- game pass ids the owner gave this player for free
	tag: string, -- Config/Tags id the owner gave this player, or "" for none
	potionStock: { window: number, bought: { [string]: number } }, -- potions bought this hour
	settings: { [string]: boolean | string }, -- see Config/PlayerSettings
	-- Gem cosmetics (Config/Cosmetics): ids owned, and category -> the equipped id. Looks only.
	cosmetics: { owned: { [string]: boolean }, equipped: { [string]: string } },
	friends: number?, -- not saved; FriendService fills it in each session
}

local VERSION = 6

-- MIGRATIONS[n] turns version n data into version n + 1 data.
local MIGRATIONS: { [number]: (any) -> any } = {
	-- v2 added totalEarned, lastOnline, seen, ownedEver, daily and quests; defaults fill them in.
	[1] = function(raw)
		return raw
	end,
	-- v3 added the dice inventory; it starts empty.
	[2] = function(raw)
		return raw
	end,
	-- v4 added potion boosts and pets; they start empty.
	[3] = function(raw)
		return raw
	end,
	-- v5 moved the base's brainrots from a list into numbered slots, added the brainrot inventory
	-- and gems, and paid gems once for everything already in the Index.
	[4] = function(raw)
		raw.placed = {}
		if type(raw.ownedBrainrots) == "table" then
			for i, key in raw.ownedBrainrots do
				if type(i) == "number" then
					raw.placed[tostring(i)] = key
				end
			end
		end
		raw.ownedBrainrots = nil
		local gems = 0
		if type(raw.ownedEver) == "table" then
			for key, value in raw.ownedEver do
				if type(key) == "string" and value == true then
					gems += Economy.gemsFor(key)
				end
			end
		end
		raw.gems = gems
		return raw
	end,
	-- v6 added gem cosmetics; nothing owned yet.
	[5] = function(raw)
		return raw
	end,
}

local function defaultSettings(): { [string]: boolean | string }
	local settings = {}
	for name, option in PlayerSettings do
		settings[name] = option.default
	end
	return settings
end

local function new(): PlayerData
	return {
		version = VERSION,
		cash = Settings.StartingCash,
		uncollected = 0,
		padCash = {},
		gems = 0,
		placed = {},
		inventory = {},
		upgrades = {},
		rebirths = 0,
		playtime = 0,
		totalEarned = 0,
		lastOnline = 0,
		seen = {},
		ownedEver = {},
		daily = { lastDay = 0, streak = 0 },
		quests = { day = 0, progress = {}, claimed = {} },
		dice = {},
		boosts = {},
		potions = {},
		pets = {},
		equippedPet = nil,
		freeDiceAt = 0,
		giftedPasses = {},
		tag = "",
		potionStock = { window = 0, bought = {} },
		settings = defaultSettings(),
		cosmetics = { owned = {}, equipped = {} },
	}
end

local function isNonNegative(value: any): boolean
	return type(value) == "number" and value == value and value >= 0 and value < math.huge
end

local function numberOr(value: any, default: number): number
	return if isNonNegative(value) then value else default
end

local function copyNumberMap(raw: any, into: { [string]: number }, floor: boolean)
	if type(raw) ~= "table" then
		return
	end
	for key, value in raw do
		if type(key) == "string" and isNonNegative(value) then
			into[key] = if floor then math.floor(value) else value
		end
	end
end

local function copyTrueSet(raw: any, into: { [string]: boolean })
	if type(raw) ~= "table" then
		return
	end
	for key, value in raw do
		if type(key) == "string" and value == true then
			into[key] = true
		end
	end
end

-- Whether a saved unit key names a brainrot and variant that still exist.
local function validKey(key: any): boolean
	if type(key) ~= "string" then
		return false
	end
	local id, variant = Variants.parse(key)
	return Brainrots.byId[id] ~= nil and Variants.byId[variant] ~= nil
end

-- Whether a saved option value is allowed for that option.
local function validSetting(option: PlayerSettings.Option, value: any): boolean
	if type(option.default) == "boolean" then
		return type(value) == "boolean"
	end
	return type(value) == "string"
		and option.choices ~= nil
		and table.find(option.choices, value) ~= nil
end

-- Turns whatever the DataStore returned into valid PlayerData, filling in defaults.
local function migrate(raw: any): PlayerData
	if type(raw) ~= "table" then
		return new()
	end

	local version = if type(raw.version) == "number" then raw.version else 1
	if version > VERSION then
		warn(`[DataTemplate] Data is version {version}, newer than this server's {VERSION}`)
	end
	while version < VERSION do
		local step = MIGRATIONS[version]
		if step then
			raw = step(raw)
		end
		version += 1
	end

	local data = new()
	data.cash = numberOr(raw.cash, data.cash)
	data.uncollected = numberOr(raw.uncollected, 0)
	copyNumberMap(raw.padCash, data.padCash, false)
	-- Cash on pads that no longer exist stays in `uncollected` and is paid on the next collect.
	for slot in data.padCash do
		if (tonumber(slot) or 0) > Settings.MaxSlots then
			data.padCash[slot] = nil
		end
	end
	data.gems = math.floor(numberOr(raw.gems, 0))
	data.rebirths = math.floor(numberOr(raw.rebirths, 0))
	data.playtime = numberOr(raw.playtime, 0)
	-- Older saves missed offline earnings, sells and quest cash; nobody can hold more cash than
	-- they ever earned, so the Top Earned board starts at least at the current cash.
	data.totalEarned = math.max(numberOr(raw.totalEarned, 0), data.cash)
	data.lastOnline = numberOr(raw.lastOnline, 0)
	data.freeDiceAt = numberOr(raw.freeDiceAt, 0)

	-- Brainrots (or variants) removed from the game are dropped. Ones on pedestals that no longer
	-- exist (the base used to have more) go to the inventory.
	local offBase: { string } = {}
	if type(raw.placed) == "table" then
		for slot, key in raw.placed do
			local number = tonumber(slot)
			if number and number >= 1 and number == number // 1 and validKey(key) then
				if number <= Settings.MaxSlots then
					data.placed[tostring(number)] = key
				else
					table.insert(offBase, key)
				end
			end
		end
	end
	if type(raw.inventory) == "table" then
		for _, key in raw.inventory do
			if validKey(key) and #data.inventory < Settings.InventoryLimit then
				table.insert(data.inventory, key)
			end
		end
	end
	for _, key in offBase do
		table.insert(data.inventory, key) -- even past the limit, so nothing is lost
	end
	copyNumberMap(raw.upgrades, data.upgrades, true)
	copyTrueSet(raw.seen, data.seen)
	copyTrueSet(raw.ownedEver, data.ownedEver)
	copyNumberMap(raw.dice, data.dice, true)
	copyNumberMap(raw.boosts, data.boosts, true)
	copyNumberMap(raw.potions, data.potions, true)
	copyTrueSet(raw.pets, data.pets)
	copyTrueSet(raw.giftedPasses, data.giftedPasses)
	if type(raw.potionStock) == "table" then
		data.potionStock.window = math.floor(numberOr(raw.potionStock.window, 0))
		copyNumberMap(raw.potionStock.bought, data.potionStock.bought, true)
	end
	if type(raw.tag) == "string" and Tags.byId[raw.tag] then
		data.tag = raw.tag
	end
	if type(raw.equippedPet) == "string" and data.pets[raw.equippedPet] then
		data.equippedPet = raw.equippedPet
	end

	-- Cosmetics removed from the game are dropped; an equip must be owned and in its category.
	if type(raw.cosmetics) == "table" then
		copyTrueSet(raw.cosmetics.owned, data.cosmetics.owned)
		for id in data.cosmetics.owned do
			if not Cosmetics.byId[id] then
				data.cosmetics.owned[id] = nil
			end
		end
		local equipped = raw.cosmetics.equipped
		if type(equipped) == "table" then
			for _, category in Cosmetics.CATEGORIES do
				local id = equipped[category]
				local def = if type(id) == "string" then Cosmetics.byId[id] else nil
				if def and def.category == category and data.cosmetics.owned[def.id] then
					data.cosmetics.equipped[category] = def.id
				end
			end
		end
	end

	if type(raw.settings) == "table" then
		for name, option in PlayerSettings do
			if validSetting(option, raw.settings[name]) then
				data.settings[name] = raw.settings[name]
			end
		end
	end

	if type(raw.daily) == "table" then
		data.daily.lastDay = math.floor(numberOr(raw.daily.lastDay, 0))
		data.daily.streak = math.floor(numberOr(raw.daily.streak, 0))
	end
	if type(raw.quests) == "table" then
		data.quests.day = math.floor(numberOr(raw.quests.day, 0))
		copyNumberMap(raw.quests.progress, data.quests.progress, false)
		copyTrueSet(raw.quests.claimed, data.quests.claimed)
	end
	return data
end

return {
	VERSION = VERSION,
	new = new,
	migrate = migrate,
	validSetting = validSetting,
}
