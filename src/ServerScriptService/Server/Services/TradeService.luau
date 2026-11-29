--!strict
-- Trading brainrots between two players. Walk up to a player and hold T (their Trade prompt) to
-- send a request; once they accept, both get a trade window. Each side offers inventory
-- brainrots (not placed ones), and the swap happens when both press Ready. The two offers' income
-- must be within Settings.TradeMaxDifference (10%) of each other. Changing an offer clears both
-- Ready marks, so nobody can swap something out at the last second. The server checks every
-- brainrot again right before the swap. Every finished trade is written to the "TradeLog"
-- DataStore (key "<UTC date>/<id>"), so scam or duplication reports can be checked later.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Net = require(ReplicatedStorage.Shared.Net)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local BrainrotService = require(script.Parent.BrainrotService)
local DataService = require(script.Parent.DataService)

local TradeService = {}

type Side = { player: Player, offer: { string }, ready: boolean }
type Session = { a: Side, b: Side }

local sessions: { [Player]: Session } = {}
local invites: { [Player]: { from: Player, expires: number } } = {} -- keyed by who was asked
local canRequest = RateLimit.new(3)
local canAct = RateLimit.new(Settings.RequestCooldown)

local logStore: DataStore? = nil
local inviteRemote = Net.event("TradeInvite")
local updateRemote = Net.event("TradeUpdate")

local function sides(session: Session, player: Player): (Side, Side)
	if session.a.player == player then
		return session.a, session.b
	end
	return session.b, session.a
end

local function count(list: { string }, key: string): number
	local n = 0
	for _, other in list do
		if other == key then
			n += 1
		end
	end
	return n
end

-- Sends each side what the window should show.
local function push(session: Session)
	for _, side in { session.a, session.b } do
		local mine, theirs = sides(session, side.player)
		local balanced, myValue, theirValue = Economy.tradeBalanced(mine.offer, theirs.offer)
		updateRemote:FireClient(side.player, {
			balanced = balanced,
			myValue = myValue,
			theirValue = theirValue,
			partner = theirs.player.DisplayName,
			mine = mine.offer,
			theirs = theirs.offer,
			myReady = mine.ready,
			theirReady = theirs.ready,
		})
	end
end

local function close(session: Session, message: string?)
	for _, side in { session.a, session.b } do
		sessions[side.player] = nil
		if side.player.Parent then
			updateRemote:FireClient(side.player, nil)
			if message then
				Notify.send(side.player, message, "info")
			end
		end
	end
end

-- Every offered brainrot must still be in its owner's inventory, and both must have room.
local function valid(session: Session): boolean
	for _, side in { session.a, session.b } do
		local _, other = sides(session, side.player)
		local data = DataService.get(side.player)
		if not data then
			return false
		end
		for _, key in side.offer do
			if count(data.inventory, key) < count(side.offer, key) then
				return false
			end
		end
		if #data.inventory - #side.offer + #other.offer > Settings.InventoryLimit then
			Notify.send(side.player, "Your inventory would be too full for this trade.", "error")
			return false
		end
	end
	return true
end

-- Records a finished trade. Runs in the background; a failed write only warns.
local function logTrade(session: Session)
	local store = logStore
	if not store then
		return
	end
	local entry = {
		time = os.time(),
		a = {
			userId = session.a.player.UserId,
			name = session.a.player.Name,
			gave = table.clone(session.a.offer),
		},
		b = {
			userId = session.b.player.UserId,
			name = session.b.player.Name,
			gave = table.clone(session.b.offer),
		},
	}
	local key = `{os.date("!%Y-%m-%d")}/{HttpService:GenerateGUID(false)}`
	task.spawn(function()
		local ok, err = pcall(store.SetAsync, store, key, entry)
		if not ok then
			warn(`[TradeService] Could not log trade {key}: {err}`)
		end
	end)
end

local function swap(session: Session)
	if not valid(session) or not Economy.tradeBalanced(session.a.offer, session.b.offer) then
		close(session, "Trade cancelled: something changed.")
		return
	end
	for _, side in { session.a, session.b } do
		local data = DataService.get(side.player) :: any
		local _, other = sides(session, side.player)
		for _, key in side.offer do
			table.remove(data.inventory, table.find(data.inventory, key) :: number)
		end
		for _, key in other.offer do
			table.insert(data.inventory, key)
		end
	end
	for _, side in { session.a, session.b } do
		BrainrotService.changed(side.player) -- also takes away any held Tool of a traded brainrot
		DataService.saveNow(side.player)
	end
	logTrade(session)
	close(session, "Trade complete!")
end

local function begin(a: Player, b: Player)
	local session = {
		a = { player = a, offer = {}, ready = false },
		b = { player = b, offer = {}, ready = false },
	}
	sessions[a] = session
	sessions[b] = session
	push(session)
end

-- Someone held the Trade prompt on `target`.
local function request(from: Player, target: Player)
	if
		from == target
		or not canRequest(from)
		or not DataService.get(from)
		or not DataService.get(target)
	then
		return
	end
	if sessions[from] or sessions[target] then
		Notify.send(from, `{target.DisplayName} is already trading.`, "error")
		return
	end
	-- If they already asked us, this is a yes.
	local theirs = invites[from]
	if theirs and theirs.from == target and os.clock() < theirs.expires then
		invites[from] = nil
		begin(target, from)
		return
	end
	invites[target] = { from = from, expires = os.clock() + Settings.TradeRequestSeconds }
	inviteRemote:FireClient(target, from, Settings.TradeRequestSeconds)
	Notify.send(from, `Trade request sent to {target.DisplayName}.`, "info")
end

local function respond(player: Player, accept: unknown)
	local invite = invites[player]
	invites[player] = nil
	if not invite or typeof(accept) ~= "boolean" or not invite.from.Parent then
		return
	end
	if not accept then
		Notify.send(invite.from, `{player.DisplayName} declined your trade.`, "error")
	elseif os.clock() < invite.expires and not sessions[player] and not sessions[invite.from] then
		begin(invite.from, player)
	end
end

local function action(player: Player, kind: unknown, arg: unknown)
	local session = sessions[player]
	if not session or not canAct(player) then
		return
	end
	local mine, theirs = sides(session, player)
	local data = DataService.get(player)
	if kind == "cancel" then
		close(session, `Trade cancelled by {player.DisplayName}.`)
		return
	elseif kind == "ready" then
		if not mine.ready and not Economy.tradeBalanced(mine.offer, theirs.offer) then
			Notify.send(player, "Both sides must be worth about the same (within 10%).", "error")
			return
		end
		mine.ready = not mine.ready
		if mine.ready and theirs.ready then
			swap(session)
			return
		end
	elseif kind == "add" and typeof(arg) == "string" and data then
		if
			#mine.offer >= Settings.TradeMaxUnits
			or count(data.inventory, arg) <= count(mine.offer, arg)
		then
			return
		end
		table.insert(mine.offer, arg)
		mine.ready, theirs.ready = false, false
	elseif kind == "remove" and typeof(arg) == "number" and mine.offer[arg] then
		table.remove(mine.offer, arg)
		mine.ready, theirs.ready = false, false
	else
		return
	end
	push(session)
end

-- A Trade prompt (key T) on every character, hidden on the player's own character by the client.
local function addPrompt(player: Player, character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not root then
		return
	end
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "TradePrompt"
	prompt.ActionText = "Trade"
	prompt.ObjectText = player.DisplayName
	prompt.KeyboardKeyCode = Enum.KeyCode.T
	prompt.HoldDuration = 0.3
	prompt.MaxActivationDistance = 12
	prompt.RequiresLineOfSight = false
	prompt:SetAttribute("OwnerUserId", player.UserId)
	prompt:SetAttribute("TradePrompt", true)
	prompt.Triggered:Connect(function(who: Player)
		request(who, player)
	end)
	prompt.Parent = root
end

function TradeService.start()
	local ok, result = pcall(DataStoreService.GetDataStore, DataStoreService, "TradeLog")
	if ok then
		logStore = result
	else
		warn(`[TradeService] Trade log unavailable: {result}`)
	end
	Net.event("TradeRespond").OnServerEvent:Connect(respond)
	Net.event("TradeAction").OnServerEvent:Connect(action)
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function(character)
			addPrompt(player, character)
		end)
		if player.Character then
			task.spawn(addPrompt, player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player: Player)
		invites[player] = nil
		local session = sessions[player]
		if session then
			close(session, `Trade cancelled: {player.DisplayName} left.`)
		end
	end)
end

return TradeService
