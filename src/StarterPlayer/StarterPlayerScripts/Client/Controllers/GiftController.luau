--!strict
-- Free playtime gifts (Config/Rewards.Gifts): a button left of the Settings gear counts down to
-- the next gift and turns green when it's ready. The server checks the time again when it's claimed.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Rewards = require(ReplicatedStorage.Shared.Config.Rewards)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local RewardsController = require(script.Parent.RewardsController)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme

local GiftController = {}

local player = Players.LocalPlayer
local claimGift = Net.event("ClaimGift")

-- The first gift not opened yet this session, or nil when all are open.
local function nextGift(): number?
	for i in Rewards.Gifts do
		if player:GetAttribute(`Gift{i}`) ~= true then
			return i
		end
	end
	return nil
end

local function secondsPlayed(): number
	local start = player:GetAttribute("SessionStart")
	return if type(start) == "number" then workspace:GetServerTimeNow() - start else 0
end

function GiftController.start()
	-- In the top right corner frame, which scales with the screen, just left of the gear.
	local holder = Components.create("Frame", {
		Name = "Gift",
		Size = UDim2.fromOffset(190, 52),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -80, 0, 9),
		BackgroundTransparency = 1,
		Parent = UIController.corner(),
	})
	local button = Components.button({
		Text = "",
		Color = Theme.Disabled,
		Size = UDim2.fromScale(1, 1),
		MaxTextSize = 18,
		Parent = holder,
	}, function()
		local index = nextGift()
		if index and secondsPlayed() >= Rewards.Gifts[index].minutes * 60 then
			claimGift:FireServer(index)
		end
	end)
	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt: number)
		elapsed += dt
		if elapsed < 0.25 then
			return
		end
		elapsed = 0
		local index = nextGift()
		holder.Visible = index ~= nil and player:GetAttribute("SessionStart") ~= nil
		if not index then
			return
		end
		local gift = Rewards.Gifts[index]
		local left = gift.minutes * 60 - secondsPlayed()
		local income = if State.data then Economy.incomePerSecond(State.data) else 0
		if left <= 0 then
			button.Text = `FREE GIFT! Tap to open\n{RewardsController.describe(gift.prize, income)}`
			button.BackgroundColor3 = Theme.Green
		else
			button.Text = `Free gift in {Format.duration(left)}`
			button.BackgroundColor3 = Theme.Purple
		end
	end)
end

return GiftController
