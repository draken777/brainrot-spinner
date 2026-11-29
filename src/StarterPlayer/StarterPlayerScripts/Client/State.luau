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

-- The exact cash is the player's "Cash" attribute (leaderstats only holds the short text).
function State.cash(): number
	local cash = player:GetAttribute("Cash")
	return if type(cash) == "number" then cash else 0
end

function State.income(): number
	local income = player:GetAttribute("Income")
	return if type(income) == "number" then income else 0
end

function State.start()
	-- The server sends the whole table first, then only the fields that changed. Each update
	-- builds a new table, so code holding the old one still sees the old values.
	Net.event("PlayerState").OnClientEvent
		:Connect(function(payload: any, full: boolean?, removed: { string }?)
			if full or State.data == nil then
				State.data = payload
			else
				local merged = table.clone(State.data)
				for field, value in payload do
					merged[field] = value
				end
				for _, field in removed or {} do
					merged[field] = nil
				end
				State.data = merged
			end
			State.changed:Fire()
		end)

	local last = State.cash()
	-- Deferred, so controllers started after State still get the first value.
	task.defer(function()
		State.cashChanged:Fire(State.cash(), State.cash())
	end)
	player:GetAttributeChangedSignal("Cash"):Connect(function()
		local value = State.cash()
		State.cashChanged:Fire(value, last)
		last = value
	end)
end

return State
