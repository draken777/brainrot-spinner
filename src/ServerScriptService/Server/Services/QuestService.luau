--!strict
-- Rewards: the daily login prize (a 7-day cycle ending in a rare dice), free playtime gifts, and
-- daily quests that pay gems. See Config/Rewards.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Potions = require(ReplicatedStorage.Shared.Config.Potions)
local Rewards = require(ReplicatedStorage.Shared.Config.Rewards)
local DataTemplate = require(script.Parent.Parent.Data.DataTemplate)
local QuestProgress = require(script.Parent.Parent.Data.QuestProgress)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)
local DiceService = require(script.Parent.DiceService)
local PotionService = require(script.Parent.PotionService)

local QuestService = {}

local canClaim = RateLimit.new(0.5)
-- When each player joined, and which playtime gifts they've opened this session.
local joinedAt: { [Player]: number } = {}
local giftsClaimed: { [Player]: { [number]: boolean } } = {}

-- Hands out a prize and returns a short description of it, like "$1.2K + 3 gems".
local function givePrize(
	player: Player,
	data: DataTemplate.PlayerData,
	prize: Rewards.Prize
): string
	local parts = {}
	local income = Economy.incomePerSecond(data)
	local cash = Rewards.cashFor(prize, income)
	if cash > 0 then
		CashService.earn(player, cash)
		table.insert(parts, Format.money(cash))
	end
	if prize.gems then
		data.gems += prize.gems
		table.insert(parts, `{prize.gems} gems`)
	end
	if prize.rareDice then
		local dice = Rewards.rareDiceFor(income)
		DiceService.give(player, dice.id, 1)
		table.insert(parts, `a {dice.displayName}`)
	end
	if prize.potion then
		local potion = Potions.byId[prize.potion]
		PotionService.give(player, potion.id, 1) -- goes to the Inventory's Potions tab
		table.insert(parts, `a {potion.displayName}`)
	end
	DataService.markChanged(player)
	return table.concat(parts, " + ")
end

local function onClaimDaily(player: Player)
	local data = DataService.get(player)
	if not data or not canClaim(player) then
		return
	end
	local today = Rewards.today()
	if data.daily.lastDay == today then
		Notify.send(player, "You already claimed today's reward. Come back tomorrow!", "error")
		return
	end

	local streak = if data.daily.lastDay == today - 1 then data.daily.streak + 1 else 1
	data.daily = { lastDay = today, streak = streak }
	local day = Rewards.dailyIndex(streak)
	local got = givePrize(player, data, Rewards.Daily[day])
	Notify.send(player, `Day {day} reward: {got}!`, "reward")
end

local function onClaimQuest(player: Player, questId: unknown)
	if typeof(questId) ~= "string" or not canClaim(player) then
		return
	end
	local def = Rewards.questById[questId]
	local data = DataService.get(player)
	if not def or not data then
		return
	end

	QuestProgress.ensureToday(data)
	local progress = data.quests.progress[def.id] or 0
	if data.quests.claimed[def.id] or progress < def.target then
		return
	end
	data.quests.claimed[def.id] = true
	data.gems += def.gems
	DataService.markChanged(player)
	Notify.send(player, `Quest done: {def.displayName}. +{def.gems} gems`, "reward")
end

local function onClaimGift(player: Player, index: unknown)
	local data = DataService.get(player)
	local gift = if typeof(index) == "number" then Rewards.Gifts[index] else nil
	local claimed = giftsClaimed[player]
	if not data or not gift or not claimed or claimed[index :: number] or not canClaim(player) then
		return
	end
	if os.clock() - (joinedAt[player] or os.clock()) < gift.minutes * 60 then
		return -- not ready yet
	end
	claimed[index :: number] = true
	player:SetAttribute(`Gift{index}`, true)
	local got = givePrize(player, data, gift.prize)
	Notify.send(player, `Free gift: {got}!`, "reward")
end

function QuestService.start()
	Net.event("ClaimDaily").OnServerEvent:Connect(onClaimDaily)
	Net.event("ClaimQuest").OnServerEvent:Connect(onClaimQuest)
	Net.event("ClaimGift").OnServerEvent:Connect(onClaimGift)
	DataService.profileLoaded:Connect(function(player: Player)
		local data = DataService.get(player)
		if data then
			QuestProgress.ensureToday(data)
		end
		-- Playtime gifts count from when the player's data is ready. The client times its
		-- countdown from this attribute.
		joinedAt[player] = os.clock()
		giftsClaimed[player] = {}
		player:SetAttribute("SessionStart", workspace:GetServerTimeNow())
	end)
	Players.PlayerRemoving:Connect(function(player: Player)
		joinedAt[player] = nil
		giftsClaimed[player] = nil
	end)
end

return QuestService
