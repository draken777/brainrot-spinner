--!strict
-- Loads each player's data on join and saves it on leave, every autosave and on shutdown.
-- Other services read and change data through DataService.get; this module does all DataStore calls.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Signal = require(ReplicatedStorage.Shared.Util.Signal)
local DataTemplate = require(script.Parent.Parent.Data.DataTemplate)

type PlayerData = DataTemplate.PlayerData

type Profile = {
	data: PlayerData,
	canSave: boolean, -- false for unsaved Studio fallback data
	released: boolean,
	playtimeStamp: number,
}

local STORE_NAME = "PlayerData"
local MAX_ATTEMPTS = 3
local SHUTDOWN_TIMEOUT = 25
local STUDIO_NO_ACCESS = "Studio access to APIs is not allowed"

local DataService = {}

-- Fires once a player's data is loaded and DataService.get(player) is safe to use.
DataService.profileLoaded = Signal.new() :: Signal.Signal<Player>
-- Fires after a service calls markChanged; SyncService uses it to update the client.
DataService.changed = Signal.new() :: Signal.Signal<Player>

local store: DataStore? = nil
local profiles: { [Player]: Profile } = {}
local activeSaves = 0

local function keyFor(player: Player): string
	return `player_{player.UserId}`
end

-- Calls fn up to MAX_ATTEMPTS times, waiting longer after each failure.
local function retry(label: string, fn: () -> any): (boolean, any)
	for attempt = 1, MAX_ATTEMPTS do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		warn(`[DataService] {label} failed (attempt {attempt}/{MAX_ATTEMPTS}): {result}`)
		if string.find(tostring(result), STUDIO_NO_ACCESS, 1, true) then
			break -- retrying can't fix a Studio setting
		end
		if attempt < MAX_ATTEMPTS then
			task.wait(2 ^ attempt)
		end
	end
	return false, nil
end

local function loadPlayer(player: Player)
	if profiles[player] then
		return
	end

	local ok, raw = false, nil
	local currentStore = store
	if currentStore then
		ok, raw = retry(`Load {player.Name}`, function()
			return currentStore:GetAsync(keyFor(player))
		end)
	end

	if player.Parent ~= Players then
		return -- left while loading
	end

	if not ok then
		if not RunService:IsStudio() then
			-- Never hand out default data that would overwrite the real save.
			player:Kick("Your data could not be loaded. Please rejoin.")
			return
		end
		warn(
			`[DataService] {player.Name} gets unsaved data. Turn on Studio Access to API Services to test saving.`
		)
	end

	profiles[player] = {
		data = DataTemplate.migrate(raw),
		canSave = ok,
		released = false,
		playtimeStamp = os.clock(),
	}
	DataService.profileLoaded:Fire(player)
end

local function savePlayer(player: Player, profile: Profile)
	local now = os.clock()
	profile.data.playtime += now - profile.playtimeStamp
	profile.data.lastOnline = os.time()
	profile.playtimeStamp = now

	local currentStore = store
	if not profile.canSave or not currentStore then
		return
	end

	activeSaves += 1
	local ok = retry(`Save {player.Name}`, function()
		currentStore:UpdateAsync(keyFor(player), function()
			return profile.data
		end)
	end)
	activeSaves -= 1

	if not ok then
		warn(`[DataService] Gave up saving {player.Name}; the next save will try again`)
	end
end

-- Saves one last time and forgets the player. Safe to call more than once.
local function releasePlayer(player: Player)
	local profile = profiles[player]
	if not profile or profile.released then
		return
	end
	profile.released = true
	savePlayer(player, profile)
	profiles[player] = nil
end

function DataService.get(player: Player): PlayerData?
	local profile = profiles[player]
	return if profile then profile.data else nil
end

-- Wipes a player's progress back to a brand-new player's and saves it. The caller kicks them,
-- so every service starts fresh when they rejoin.
function DataService.reset(player: Player)
	local profile = profiles[player]
	if profile then
		profile.data = DataTemplate.new()
		savePlayer(player, profile)
	end
end

-- Saves right away (after a trade, so both sides are stored close together).
function DataService.saveNow(player: Player)
	local profile = profiles[player]
	if profile and not profile.released then
		task.spawn(savePlayer, player, profile)
	end
end

-- Call after changing data the client should see (anything except cash, which leaderstats shows).
function DataService.markChanged(player: Player)
	if profiles[player] then
		DataService.changed:Fire(player)
	end
end

function DataService.start()
	local ok, result = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	end)
	if ok then
		store = result
	else
		warn(`[DataService] DataStore unavailable: {result}`)
	end

	Players.PlayerAdded:Connect(loadPlayer)
	Players.PlayerRemoving:Connect(releasePlayer)
	for _, player in Players:GetPlayers() do
		task.spawn(loadPlayer, player)
	end

	task.spawn(function()
		while true do
			task.wait(Settings.AutosaveSeconds)
			for player, profile in profiles do
				if not profile.released then
					task.spawn(savePlayer, player, profile)
				end
			end
		end
	end)

	game:BindToClose(function()
		for player in profiles do
			task.spawn(releasePlayer, player)
		end
		local deadline = os.clock() + SHUTDOWN_TIMEOUT
		while activeSaves > 0 and os.clock() < deadline do
			task.wait(0.1)
		end
	end)
end

return DataService
