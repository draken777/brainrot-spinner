--!strict
-- The player's dice inventory: keeps one hotbar Tool per kind of dice they hold, and rolls a
-- dice when its Tool is used. The server picks the result and spends the dice.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Dice = require(ReplicatedStorage.Shared.Config.Dice)
local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Economy = require(ReplicatedStorage.Shared.Economy)
local Net = require(ReplicatedStorage.Shared.Net)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local QuestProgress = require(script.Parent.Parent.Data.QuestProgress)
local Notify = require(script.Parent.Parent.Util.Notify)
local DiceTool = require(script.Parent.Parent.World.DiceTool)
local BrainrotService = require(script.Parent.BrainrotService)
local DataService = require(script.Parent.DataService)

local DiceService = {}

-- Multiplies single variants' chances while a luck event runs; set by EventService.
DiceService.variantBoosts = {} :: { [string]: number }

local ANNOUNCE_FROM_ORDER = 4 -- Legendary and rarer rolls are announced to everyone
local ANNOUNCE_VARIANT_CHANCE = 1 -- so are variants this rare (percent) or rarer
local STARTER_DICE = Dice.list[1] -- the cheapest dice, given free when a player has no way to roll
local STARTER_CHECK_SECONDS = 5
local AUTO_SPIN_TICK = 0.25
local REVEAL_SECONDS = 3 -- the client's roll animation; news of the result waits this long

local rollResult = Net.event("RollResult")
local announce = Net.event("Announce")
local random = Random.new()
local lastRoll: { [Player]: number } = {}

-- Seconds between rolls: the rolling animation's length, shorter with Auto Skip or Speed Boost.
local function rollCooldown(player: Player): number
	local seconds = if GamePasses.owns(player, "autoSkip")
		then GamePasses.SkipRollSeconds
		else GamePasses.NormalRollSeconds
	if GamePasses.owns(player, "speed") then
		seconds *= GamePasses.SpeedRollSeconds / GamePasses.NormalRollSeconds
	end
	return seconds
end

-- Each dice's pool grouped by rarity, checked once at startup.
local poolsByRarity: { [string]: { [string]: { string } } } = {}
for _, def in Dice.list do
	local groups: { [string]: { string } } = {}
	for _, id in def.pool do
		local brainrot = Brainrots.byId[id]
		assert(brainrot, `Dice {def.id} lists unknown brainrot {id}`)
		groups[brainrot.rarity] = groups[brainrot.rarity] or {}
		table.insert(groups[brainrot.rarity], id)
	end
	for rarity in def.weights do
		assert(groups[rarity], `Dice {def.id} has odds for {rarity} but no {rarity} brainrot`)
	end
	poolsByRarity[def.id] = groups
end

-- Picks a rarity using the dice's odds, with luck boosting everything above the most common one.
local function pickRarity(def: Dice.DiceDef, luck: number): string
	local rarities = Dice.raritiesOf(def)
	local weights, total = {}, 0
	for i, rarity in rarities do
		weights[i] = def.weights[rarity] * (if i > 1 then luck else 1)
		total += weights[i]
	end
	local pick = random:NextNumber(0, total)
	for i, rarity in rarities do
		pick -= weights[i]
		if pick <= 0 then
			return rarity
		end
	end
	return rarities[1]
end

local function findTool(player: Player, diceId: string): Tool?
	for _, container in { player:FindFirstChildOfClass("Backpack"), player.Character } do
		if container then
			for _, child in container:GetChildren() do
				if child:IsA("Tool") and child:GetAttribute("DiceId") == diceId then
					return child
				end
			end
		end
	end
	return nil
end

-- Rolls one of the player's dice. Returns "full" when the inventory has no room.
local function roll(player: Player, diceId: string): string?
	local def = Dice.byId[diceId]
	local data = DataService.get(player)
	if not def or not data or (data.dice[diceId] or 0) < 1 then
		return nil
	end
	if #data.inventory >= Settings.InventoryLimit then
		Notify.send(player, "Your inventory is full! Place or sell some brainrots.", "error")
		return "full"
	end
	local now = os.clock()
	if now - (lastRoll[player] or 0) < rollCooldown(player) then
		return nil
	end
	lastRoll[player] = now

	local luck = Economy.luckMultiplier(data)
		* (if GamePasses.owns(player, "luck") then GamePasses.LuckMultiplier else 1)
	local ids = poolsByRarity[diceId][pickRarity(def, luck)]
	local id = ids[random:NextInteger(1, #ids)]
	local variant = Variants.pick(random, luck, DiceService.variantBoosts)
	local skipsAnimation = GamePasses.owns(player, "autoSkip")
		and data.settings.skipAnimation == true
	local revealIn = if skipsAnimation then 0 else REVEAL_SECONDS
	local key, autoSold = BrainrotService.grant(player, id, variant, revealIn)
	if not key then
		return nil
	end
	data.dice[diceId] -= 1
	data.seen[id] = true
	QuestProgress.add(data, "rolls", 1)
	DataService.markChanged(player)
	DiceService.syncTools(player)
	rollResult:FireClient(player, diceId, key, autoSold)

	-- Rare rolls go in everyone's chat, colored by rarity or mutation (AnnouncementController).
	local brainrot = Brainrots.byId[id]
	local rareVariant = Variants.byId[variant].chance > 0
		and Variants.byId[variant].chance <= ANNOUNCE_VARIANT_CHANCE
	if Rarities[brainrot.rarity].order >= ANNOUNCE_FROM_ORDER or rareVariant then
		task.delay(revealIn, function()
			announce:FireAllClients(
				player.DisplayName,
				BrainrotService.unitName(key),
				brainrot.rarity,
				variant,
				player.UserId
			)
		end)
	end
	return nil
end

-- Rolls the dice the player is holding, if any. For Auto Spin.
function DiceService.rollHeld(player: Player): string?
	local tool = player.Character and player.Character:FindFirstChildOfClass("Tool")
	local diceId = tool and tool:GetAttribute("DiceId")
	return if type(diceId) == "string" then roll(player, diceId) else nil
end

-- Makes the hotbar match the saved dice counts: one Tool per kind, named with its count.
function DiceService.syncTools(player: Player)
	local data = DataService.get(player)
	local backpack = player:FindFirstChildOfClass("Backpack")
	if not data or not backpack then
		return
	end
	for _, def in Dice.list do
		local count = data.dice[def.id] or 0
		local tool = findTool(player, def.id)
		if count <= 0 then
			if tool then
				tool:Destroy()
			end
		elseif tool then
			tool.Name = `{def.displayName} x{count}`
		else
			local newTool = DiceTool.build(def, count)
			newTool.Activated:Connect(function()
				roll(player, def.id)
			end)
			newTool.Parent = backpack
		end
	end
end

-- Adds dice to the player's inventory.
function DiceService.give(player: Player, diceId: string, amount: number)
	local data = DataService.get(player)
	if data and Dice.byId[diceId] then
		data.dice[diceId] = (data.dice[diceId] or 0) + amount
		DataService.markChanged(player)
		DiceService.syncTools(player)
	end
end

-- Makes sure nobody gets stuck: a player with no dice, no brainrots earning money, and not
-- enough cash for the cheapest dice gets a free one, at most once per FreeDiceCooldown (selling
-- every roll used to give endless free dice).
local function ensureStarterDice(player: Player)
	local data = DataService.get(player)
	if
		not data
		or next(data.placed) ~= nil
		or #data.inventory > 0
		or data.cash + data.uncollected >= STARTER_DICE.price
	then
		return
	end
	if os.time() - data.freeDiceAt < Settings.FreeDiceCooldown then
		return
	end
	for _, count in data.dice do
		if count > 0 then
			return
		end
	end
	data.freeDiceAt = os.time()
	DiceService.give(player, STARTER_DICE.id, 1)
	Notify.send(
		player,
		`Here's a free {STARTER_DICE.displayName}! Hold it and click to roll.`,
		"reward"
	)
end

-- New players get one free dice in their first hotbar slot.
local function giveWelcomeDice(player: Player)
	local data = DataService.get(player)
	if
		data
		and data.totalEarned == 0
		and next(data.ownedEver) == nil
		and next(data.dice) == nil
	then
		data.freeDiceAt = os.time()
		DiceService.give(player, STARTER_DICE.id, 1)
		Notify.send(
			player,
			`Welcome! Here's a free {STARTER_DICE.displayName}. Hold it and click to roll.`,
			"reward"
		)
	end
end

function DiceService.start()
	local function watch(player: Player)
		player.CharacterAdded:Connect(function()
			-- The backpack is rebuilt on each spawn, so hand the dice back out.
			player:WaitForChild("Backpack", 5)
			DiceService.syncTools(player)
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	DataService.profileLoaded:Connect(function(player: Player)
		giveWelcomeDice(player)
		DiceService.syncTools(player)
	end)

	task.spawn(function()
		while true do
			task.wait(STARTER_CHECK_SECONDS)
			for _, player in Players:GetPlayers() do
				ensureStarterDice(player)
			end
		end
	end)

	-- Auto Spin (free, from the side menu): keeps rolling whatever dice the player holds.
	task.spawn(function()
		while true do
			task.wait(AUTO_SPIN_TICK)
			for _, player in Players:GetPlayers() do
				local data = DataService.get(player)
				if
					data
					and data.settings.autoSpin == true
					and DiceService.rollHeld(player) == "full"
				then
					data.settings.autoSpin = false
					DataService.markChanged(player)
					Notify.send(player, "Auto Spin stopped: your inventory is full.", "error")
				end
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player: Player)
		lastRoll[player] = nil
	end)
end

return DiceService
