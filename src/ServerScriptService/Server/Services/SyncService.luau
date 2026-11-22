--!strict
-- Sends each player a copy of their own data whenever it changes, batched to once per frame.
-- Cash is not included; the client reads it from leaderstats.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local DataService = require(script.Parent.DataService)

local SyncService = {}

local remote = Net.event("PlayerState")
local pending: { [Player]: boolean } = {}

local function send(player: Player)
	pending[player] = nil
	local data = DataService.get(player)
	if data and player.Parent then
		remote:FireClient(player, data)
	end
end

local function schedule(player: Player)
	if not pending[player] then
		pending[player] = true
		task.defer(send, player)
	end
end

function SyncService.start()
	DataService.profileLoaded:Connect(schedule)
	DataService.changed:Connect(schedule)
end

return SyncService
