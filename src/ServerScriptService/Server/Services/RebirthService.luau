--!strict
-- Rebirth: pay the cost to reset cash, brainrots and dice for a permanent income multiplier.
-- Upgrades and gems stay: gems only come from first-time Index unlocks.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Rebirth = require(ReplicatedStorage.Shared.Config.Rebirth)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local BrainrotService = require(script.Parent.BrainrotService)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)
local DiceService = require(script.Parent.DiceService)

local RebirthService = {}

local canRebirth = RateLimit.new(2)

local function onRebirth(player: Player)
	if not canRebirth(player) then
		return
	end
	local data = DataService.get(player)
	if not data then
		return
	end
	local cost = Rebirth.costFor(data.rebirths)
	if data.cash < cost then
		Notify.send(player, `You need {Format.money(cost)} to rebirth.`, "error")
		return
	end

	data.rebirths += 1
	-- Dice go too. DiceService hands out a free starter dice so nobody is left unable to roll.
	data.dice = {}
	data.uncollected = 0
	data.padCash = {}
	CashService.set(player, Settings.StartingCash)
	CashService.refreshLeaderstats(player)
	BrainrotService.clearAll(player)
	DiceService.syncTools(player)
	Notify.send(
		player,
		`Rebirth {data.rebirths}! Income is now x{Rebirth.multiplierFor(data.rebirths)} forever.`,
		"reward"
	)
end

function RebirthService.start()
	Net.event("Rebirth").OnServerEvent:Connect(onRebirth)
end

return RebirthService
