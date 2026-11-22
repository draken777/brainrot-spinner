--!strict
-- The cash pads in front of each pedestal: a brainrot's income piles up on its own pad
-- (data.padCash, see CashService) until the owner steps on it. Each pad's label shows how much is
-- waiting. Pads of locked pedestals stay hidden.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local QuestProgress = require(script.Parent.Parent.Data.QuestProgress)
local DataTemplate = require(script.Parent.Parent.Data.DataTemplate)
local Notify = require(script.Parent.Parent.Util.Notify)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)
local PlotService = require(script.Parent.PlotService)

local CollectService = {}

local LABEL_SECONDS = 0.5
local PAD_COOLDOWN = 0.5

local lastCollect: { [Player]: { [number]: number } } = {}

-- Cash on the base from before pads were per pedestal: whatever isn't on a pad.
local function leftover(data: DataTemplate.PlayerData): number
	local onPads = 0
	for _, amount in data.padCash do
		onPads += amount
	end
	return math.max(0, data.uncollected - onPads)
end

local function collect(player: Player, slot: number)
	local data = DataService.get(player)
	if not data or slot > Economy.slotCount(data) then
		return
	end
	local now = os.clock()
	local times = lastCollect[player] or {}
	lastCollect[player] = times
	if now - (times[slot] or 0) < PAD_COOLDOWN then
		return
	end
	local key = tostring(slot)
	local amount = (data.padCash[key] or 0) + leftover(data)
	if amount < 1 then
		return
	end
	times[slot] = now
	amount = math.floor(amount)
	data.padCash[key] = nil
	data.uncollected = math.max(0, data.uncollected - amount)
	QuestProgress.add(data, "collects", 1)
	DataService.markChanged(player)
	if CashService.earn(player, amount) then
		Notify.send(player, `Collected {Format.money(amount)}!`, "purchase")
	end
end

local function updateLabels()
	for _, plot in PlotService.allPlots() do
		local owner = plot.owner
		local data = owner and DataService.get(owner)
		local open = if data then Economy.slotCount(data) else 0
		local auto = owner ~= nil and GamePasses.owns(owner, "autoCollect")
		local extra = if data then leftover(data) else 0
		for i, pad in plot.cashPads do
			local shown = data ~= nil and i <= open
			pad.Transparency = if shown then 0.25 else 1
			local label = plot.padLabels[i]
			if not shown or not data then
				label.Text = ""
			elseif auto then
				label.Text = "Auto"
			else
				local amount = (data.padCash[tostring(i)] or 0) + (if i == 1 then extra else 0)
				label.Text = if amount >= 1 then Format.money(amount) else "$0"
			end
		end
	end
end

function CollectService.start()
	for _, plot in PlotService.allPlots() do
		for i, pad in plot.cashPads do
			pad.Touched:Connect(function(hit: BasePart)
				local player = Players:GetPlayerFromCharacter(hit.Parent)
				if player and player == plot.owner then
					collect(player, i)
				end
			end)
		end
	end
	Players.PlayerRemoving:Connect(function(player: Player)
		lastCollect[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(LABEL_SECONDS)
			updateLabels()
		end
	end)
end

return CollectService
