--!strict
-- The client's read-only copy of its own data, kept fresh by the server.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Signal = require(ReplicatedStorage.Shared.Util.Signal)

local player = Players.LocalPlayer

local State = {
	data = nil :: any, -- PlayerData from the server; nil until it arrives
	changed = Signal.new() :: Signal.Signal<()>,
	cashChanged = Signal.new() :: Signal.Signal<(number, number)>, -- new, old
}

local cashValue: NumberValue? = nil

function State.cash(): number
	return if cashValue then cashValue.Value else 0
end

function State.income(): number
	local income = player:GetAttribute("Income")
	return if type(income) == "number" then income else 0
end

function State.start()
	Net.event("PlayerState").OnClientEvent:Connect(function(data: any)
		State.data = data
		State.changed:Fire()
	end)

	task.spawn(function()
		local leaderstats = player:WaitForChild("leaderstats")
		local cash = leaderstats:WaitForChild("Cash") :: NumberValue
		cashValue = cash
		local last = cash.Value
		State.cashChanged:Fire(last, last)
		cash.Changed:Connect(function(value: number)
			State.cashChanged:Fire(value, last)
			last = value
		end)
	end)
end

return State
