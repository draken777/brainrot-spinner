--!strict
-- Sends each player their own data whenever it changes, batched to once per frame. The first
-- send is the whole table; after that only the top-level fields that changed (compared by their
-- JSON), plus the names of fields that were removed. State on the client merges them.
-- Cash is not included; the client reads it from the player's "Cash" attribute.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local DataService = require(script.Parent.DataService)

local SyncService = {}

local remote = Net.event("PlayerState")
local pending: { [Player]: boolean } = {}
local lastSent: { [Player]: { [string]: string } } = {} -- field -> its JSON when last sent

local function encode(value: any): string
	local ok, json = pcall(HttpService.JSONEncode, HttpService, value)
	-- Something JSON can't hold: always counts as changed.
	return if ok then json else HttpService:GenerateGUID(false)
end

local function send(player: Player)
	pending[player] = nil
	local data = DataService.get(player) :: any
	if not data or not player.Parent then
		return
	end
	local previous = lastSent[player]
	local current: { [string]: string } = {}
	for field, value in data do
		current[field] = encode(value)
	end
	lastSent[player] = current
	if not previous then
		remote:FireClient(player, data, true)
		return
	end

	local changes, removed = {}, {}
	for field, json in current do
		if previous[field] ~= json then
			changes[field] = data[field]
		end
	end
	for field in previous do
		if current[field] == nil then
			table.insert(removed, field)
		end
	end
	if next(changes) ~= nil or #removed > 0 then
		remote:FireClient(player, changes, false, removed)
	end
end

local function schedule(player: Player)
	if not pending[player] then
		pending[player] = true
		task.defer(send, player)
	end
end

function SyncService.start()
	DataService.profileLoaded:Connect(function(player: Player)
		lastSent[player] = nil -- (re)loaded data: send all of it
		schedule(player)
	end)
	DataService.changed:Connect(schedule)
	Players.PlayerRemoving:Connect(function(player: Player)
		lastSent[player] = nil
		pending[player] = nil
	end)
end

return SyncService
