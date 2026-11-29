--!strict
-- Owns every player's Cash and pays income each tick: onto the cash pad of the pedestal that earned
-- it (CollectService), or straight to the player with the Auto Collect pass. Only the server writes cash; the saved value
-- lives in DataService. leaderstats shows it short ("$1.2Qi") for the player list, and the exact
-- number is the player's "Cash" attribute, which the client reads.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local DataService = require(script.Parent.DataService)

local CashService = {}

type Stats = { cash: StringValue, rebirths: IntValue }

local stats: { [Player]: Stats } = {}

local function isValidAmount(amount: number): boolean
	-- Rejects NaN, negatives and infinity.
	return amount == amount and amount >= 0 and amount < math.huge
end

-- Updates what the player list and the client see.
local function show(player: Player, playerStats: Stats, amount: number)
	playerStats.cash.Value = Format.money(amount)
	player:SetAttribute("Cash", math.floor(amount))
end

local function write(player: Player, amount: number): boolean
	local playerStats = stats[player]
	local data = DataService.get(player)
	if not playerStats or not data then
		return false
	end
	data.cash = amount
	show(player, playerStats, amount)
	return true
end

local function payOfflineEarnings(player: Player)
	local data = DataService.get(player)
	if not data or data.lastOnline <= 0 then
		return
	end
	local away = math.clamp(os.time() - data.lastOnline, 0, Settings.OfflineCapSeconds)
	local amount = math.floor(Economy.incomePerSecond(data) * away * Settings.OfflineRate)
	if amount >= 1 and CashService.earn(player, amount) then
		Notify.send(
			player,
			`Welcome back! Your brainrots earned {Format.money(amount)} while you were away.`,
			"reward"
		)
	end
end

local function setupPlayer(player: Player)
	local data = DataService.get(player)
	if stats[player] or not data then
		return
	end

	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"

	-- A StringValue, so the player list shows "$1.2Qi" instead of every digit.
	local cash = Instance.new("StringValue")
	cash.Name = "Cash"
	cash.Parent = leaderstats

	local rebirths = Instance.new("IntValue")
	rebirths.Name = "Rebirths"
	rebirths.Value = data.rebirths
	rebirths.Parent = leaderstats

	stats[player] = { cash = cash, rebirths = rebirths }
	show(player, stats[player], data.cash)
	leaderstats.Parent = player
	payOfflineEarnings(player)
end

local function payIncome()
	for player in stats do
		local data = DataService.get(player)
		if data then
			local income = Economy.incomePerSecond(data)
			player:SetAttribute("Income", income)
			if income > 0 then
				local amount = income * Settings.IncomeTickSeconds
				if GamePasses.owns(player, "autoCollect") then
					CashService.earn(player, amount)
				else
					-- Each pedestal gets its brainrot's share of the income.
					local base = Economy.baseIncome(data)
					for slot, key in data.placed do
						local share = if base > 0
							then amount * Economy.unitIncome(key) / base
							else 0
						data.padCash[slot] = (data.padCash[slot] or 0) + share
					end
					data.uncollected += amount
				end
			end
		end
	end
end

function CashService.get(player: Player): number?
	local data = DataService.get(player)
	return if data then data.cash else nil
end

-- Overwrites a player's cash.
function CashService.set(player: Player, amount: number): boolean
	return isValidAmount(amount) and write(player, amount)
end

function CashService.add(player: Player, amount: number): boolean
	local current = CashService.get(player)
	return current ~= nil and isValidAmount(amount) and write(player, current + amount)
end

-- Cash the player earned (income, offline earnings, sells, quest prizes). Also counts toward the
-- Top Earned board. Owner gifts and other transfers use CashService.add instead.
function CashService.earn(player: Player, amount: number): boolean
	local data = DataService.get(player)
	if not data or not CashService.add(player, amount) then
		return false
	end
	data.totalEarned += amount
	return true
end

-- Deducts cash only if the player can afford it. Returns whether it was spent.
function CashService.trySpend(player: Player, amount: number): boolean
	local current = CashService.get(player)
	if current == nil or not isValidAmount(amount) or current < amount then
		return false
	end
	return write(player, current - amount)
end

-- Re-reads cash and rebirths from data, e.g. after a rebirth reset.
function CashService.refreshLeaderstats(player: Player)
	local playerStats = stats[player]
	local data = DataService.get(player)
	if playerStats and data then
		show(player, playerStats, data.cash)
		playerStats.rebirths.Value = data.rebirths
	end
end

function CashService.start()
	DataService.profileLoaded:Connect(setupPlayer)
	Players.PlayerRemoving:Connect(function(player: Player)
		stats[player] = nil
	end)

	-- Players whose data loaded before this service started.
	for _, player in Players:GetPlayers() do
		setupPlayer(player)
	end

	task.spawn(function()
		while true do
			task.wait(Settings.IncomeTickSeconds)
			payIncome()
		end
	end)
end

return CashService
