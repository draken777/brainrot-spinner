--!strict
-- Loads each player's data on join and saves it on leave, every autosave and on shutdown.
-- Other services read and change data through DataService.get; this module does all DataStore calls.
--
-- Session lock: while a server has a player's data open, the save holds `session` = this server's
-- id and the last time it saved. Another server that loads the same player waits for that lock to
-- be released (the old server clears it on leave), so a quick rejoin or server hop can't load an
-- older save and duplicate brainrots. A lock nobody refreshed for SESSION_STALE seconds (a crashed
-- server) is ignored, and after LOCK_WAIT seconds the new server takes over. A server that finds
-- its lock taken stops saving that player and kicks them.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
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
local SESSION_STALE = 150 -- seconds; autosave refreshes the lock every Settings.AutosaveSeconds
local LOCK_WAIT = 30 -- seconds to wait for another server to let go before taking over
local LOCK_RETRY_SECONDS = 3
local SERVER_ID = HttpService:GenerateGUID(false)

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

-- Whether the stored save is open in another server that is still saving it.
local function lockedByOther(stored: any): boolean
	local session = if type(stored) == "table" then stored.session else nil
	return type(session) == "table"
		and session.id ~= SERVER_ID
		and type(session.time) == "number"
		and os.time() - session.time < SESSION_STALE
end

-- Reads the save and claims its lock. Waits while another server holds it, and takes it over
-- after LOCK_WAIT. Returns whether the read worked and the stored data.
local function loadAndLock(player: Player, currentStore: DataStore): (boolean, any)
	local deadline = os.clock() + LOCK_WAIT
	while true do
		local locked = false
		local takeOver = os.clock() >= deadline
		local ok, raw = retry(`Load {player.Name}`, function()
			local loaded = nil
			currentStore:UpdateAsync(keyFor(player), function(stored)
				loaded, locked = stored, false
				if type(stored) ~= "table" then
					return nil -- a new player: nothing to lock yet, the first save does it
				end
				if not takeOver and lockedByOther(stored) then
					locked = true
					return nil
				end
				stored.session = { id = SERVER_ID, time = os.time() }
				return stored
			end)
			return loaded
		end)
		if not ok or not locked then
			if ok and takeOver then
				warn(
					`[DataService] Took over {player.Name}'s data from a server that didn't let go`
				)
			end
			return ok, raw
		end
		if player.Parent ~= Players then
			return false, nil -- left while waiting
		end
		task.wait(LOCK_RETRY_SECONDS)
	end
end

local function loadPlayer(player: Player)
	if profiles[player] then
		return
	end

	local ok, raw = false, nil
	local currentStore = store
	if currentStore then
		ok, raw = loadAndLock(player, currentStore)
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
	local lost = false
	local ok = retry(`Save {player.Name}`, function()
		currentStore:UpdateAsync(keyFor(player), function(stored)
			local session = if type(stored) == "table" then stored.session else nil
			lost = type(session) == "table" and session.id ~= SERVER_ID
			if lost then
				return nil -- another server has this player now; don't overwrite its save
			end
			local out = table.clone(profile.data) :: any
			-- Released (they left or the server is closing): free the lock for the next server.
			out.session = if profile.released then nil else { id = SERVER_ID, time = os.time() }
			return out
		end)
	end)
	activeSaves -= 1

	if lost then
		profile.canSave = false
		warn(`[DataService] {player.Name}'s data is open in another server; stopped saving it here`)
		if player.Parent == Players then
			player:Kick("Your data was opened in another server. Please rejoin.")
		end
	elseif not ok then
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
