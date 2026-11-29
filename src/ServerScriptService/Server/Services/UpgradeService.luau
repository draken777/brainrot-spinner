--!strict
-- Buys upgrade levels with gems and applies their effects (slots, income, roll luck, walk speed).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Net = require(ReplicatedStorage.Shared.Net)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Upgrades = require(ReplicatedStorage.Shared.Config.Upgrades)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local BrainrotService = require(script.Parent.BrainrotService)
local DataService = require(script.Parent.DataService)

local UpgradeService = {}

local canBuy = RateLimit.new(Settings.RequestCooldown)

function UpgradeService.applyWalkSpeed(player: Player)
	local data = DataService.get(player)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if data and humanoid then
		local passBonus = if GamePasses.owns(player, "speed") then GamePasses.SpeedWalkBonus else 0
		humanoid.WalkSpeed = Economy.walkSpeed(data) + passBonus
	end
end

local function onBuy(player: Player, upgradeId: unknown)
	if typeof(upgradeId) ~= "string" or not canBuy(player) then
		return
	end
	local def = Upgrades.byId[upgradeId]
	local data = DataService.get(player)
	if not def or not data then
		return
	end

	local level = data.upgrades[def.id] or 0
	if level >= def.maxLevel then
		Notify.send(player, `{def.displayName} is already maxed.`, "error")
		return
	end
	local cost = Upgrades.costFor(def, level)
	if data.gems < cost then
		Notify.send(
			player,
			`You need {cost} gems for {def.displayName}. Unlock new brainrots in the Index to get gems!`,
			"error"
		)
		return
	end

	data.gems -= cost
	data.upgrades[def.id] = level + 1
	DataService.markChanged(player)
	BrainrotService.render(player) -- updates slots and income labels
	UpgradeService.applyWalkSpeed(player)
	Notify.send(player, `{def.displayName} is now level {level + 1}!`, "purchase")
end

function UpgradeService.start()
	Net.event("BuyUpgrade").OnServerEvent:Connect(onBuy)

	local function watch(player: Player)
		player.CharacterAdded:Connect(function(character)
			character:WaitForChild("Humanoid", 5)
			UpgradeService.applyWalkSpeed(player)
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	DataService.profileLoaded:Connect(UpgradeService.applyWalkSpeed)
end

return UpgradeService
