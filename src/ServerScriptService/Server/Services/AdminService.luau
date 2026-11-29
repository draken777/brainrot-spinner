--!strict
-- Owner-only chat commands. Only the game's owner (or the owner rank of the owning group) can
-- use them, and the check happens here on the server.
--   /kick <name> [reason]   kicks a player; the name can be the start of their username or display name
--   /event <color>          starts a luck event now, e.g. /event rainbow
--   /reset <name>           wipes a player's progress (cash, rebirths, brainrots, everything) and kicks them
--   /speed <name>, /skipanimation <name>, /luckboost <name>, /autocollect <name>
--                           gives that player the game pass for free, for good
--   /tag <tag|none> <name>  gives a player a tag from Config/Tags (e.g. /tag vip Gutdirs), with
--                           its passes, or takes it away with "none"
--   /cash <amount> [name]   gives cash (to you, or to a player); amounts like 500, 2.5M, 1T, 3Qi
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextChatService = game:GetService("TextChatService")

local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local LuckEvents = require(ReplicatedStorage.Shared.Config.LuckEvents)
local Tags = require(ReplicatedStorage.Shared.Config.Tags)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Notify = require(script.Parent.Parent.Util.Notify)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)
local EventService = require(script.Parent.EventService)
local GamePassService = require(script.Parent.GamePassService)

local AdminService = {}

local GROUP_OWNER_RANK = 255
local MAX_CASH_GIFT = 1e60
-- Letters /cash accepts after a number, e.g. 2.5M or 3qi: the same suffixes the game shows
-- (Util/Format), plus the older qd/qn spellings.
local SUFFIXES: { [string]: number } = { qd = 1e15, qn = 1e18 }
for i, suffix in Format.SUFFIXES do
	if suffix ~= "" then
		SUFFIXES[string.lower(suffix)] = 1000 ^ (i - 1)
	end
end
-- Chat command -> the game pass it gives (Config/GamePasses).
local GIFT_COMMANDS = {
	["/speed"] = "speed",
	["/skipanimation"] = "autoSkip",
	["/luckboost"] = "luck",
	["/autocollect"] = "autoCollect",
}

local function isOwner(player: Player): boolean
	if game.CreatorType == Enum.CreatorType.Group then
		local ok, rank = pcall(function()
			return player:GetRankInGroup(game.CreatorId)
		end)
		return ok and rank == GROUP_OWNER_RANK
	end
	return player.UserId == game.CreatorId
end

-- Players whose username or display name starts with `text` (case-insensitive).
local function findPlayers(text: string): { Player }
	local query = string.lower(text)
	local matches = {}
	for _, player in Players:GetPlayers() do
		local name, display = string.lower(player.Name), string.lower(player.DisplayName)
		if string.sub(name, 1, #query) == query or string.sub(display, 1, #query) == query then
			table.insert(matches, player)
		end
	end
	return matches
end

local function kick(owner: Player, args: { string })
	local target = args[2]
	if not target then
		Notify.send(owner, "Usage: /kick <name> [reason]", "error")
		return
	end
	local matches = findPlayers(target)
	if #matches == 0 then
		Notify.send(owner, `No player matches "{target}".`, "error")
		return
	elseif #matches > 1 then
		Notify.send(owner, `"{target}" matches {#matches} players. Type more of the name.`, "error")
		return
	end
	local player = matches[1]
	if player == owner then
		Notify.send(owner, "You can't kick yourself.", "error")
		return
	end
	local reason = if #args > 2
		then table.concat(args, " ", 3)
		else "You were kicked by the game owner."
	player:Kick(reason)
	Notify.send(owner, `Kicked {player.DisplayName} (@{player.Name}).`, "success")
end

-- Exactly one player matching `text`, or nil after telling the owner why not.
local function findOne(owner: Player, text: string?, usage: string): Player?
	if not text then
		Notify.send(owner, usage, "error")
		return nil
	end
	local matches = findPlayers(text)
	if #matches == 0 then
		Notify.send(owner, `No player matches "{text}".`, "error")
		return nil
	elseif #matches > 1 then
		Notify.send(owner, `"{text}" matches {#matches} players. Type more of the name.`, "error")
		return nil
	end
	return matches[1]
end

local function reset(owner: Player, args: { string })
	local player = findOne(owner, args[2], "Usage: /reset <name>")
	if not player then
		return
	elseif player == owner then
		Notify.send(owner, "You can't reset yourself.", "error")
		return
	end
	DataService.reset(player)
	player:Kick("Your progress was reset by the game owner.")
	Notify.send(owner, `Reset {player.DisplayName} (@{player.Name}) to a new player.`, "success")
end

local function giftPass(alias: string, passId: string): (Player, { string }) -> ()
	return function(owner: Player, args: { string })
		local player = findOne(owner, args[2], `Usage: {alias} <name>`)
		if player and GamePassService.gift(player, passId) then
			Notify.send(
				owner,
				`Gave {player.DisplayName} (@{player.Name}) {GamePasses.byId[passId].displayName}.`,
				"success"
			)
		end
	end
end

local function tag(owner: Player, args: { string })
	local tagId = string.lower(args[2] or "")
	if tagId == "none" then
		tagId = ""
	end
	local names = {}
	for _, def in Tags.list do
		table.insert(names, def.id)
	end
	local usage = `Usage: /tag <{table.concat(names, " | ")} | none> <name>`
	if tagId ~= "" and not Tags.byId[tagId] then
		Notify.send(owner, usage, "error")
		return
	end
	local player = findOne(owner, args[3], usage)
	if player and GamePassService.setTag(player, tagId) then
		local what = if tagId == "" then "no tag" else Tags.byId[tagId].displayName
		Notify.send(owner, `{player.DisplayName} (@{player.Name}) now has {what}.`, "success")
	end
end

-- "2.5M" -> 2500000, or nil if it isn't a positive amount.
local function parseAmount(text: string?): number?
	local number, suffix = string.match(string.lower(text or ""), "^([%d%.]+)(%a*)$")
	local value = tonumber(number)
	local scale = if suffix == "" then 1 else SUFFIXES[suffix or ""]
	if not value or not scale then
		return nil
	end
	value *= scale
	return if value > 0 and value <= MAX_CASH_GIFT then value else nil
end

local function giveCash(owner: Player, args: { string })
	local usage = "Usage: /cash <amount> [name], e.g. /cash 2.5M"
	local amount = parseAmount(args[2])
	if not amount then
		Notify.send(owner, usage, "error")
		return
	end
	local player = if args[3] then findOne(owner, args[3], usage) else owner
	if player and CashService.add(player, amount) then
		local who = if player == owner then "yourself" else `{player.DisplayName} (@{player.Name})`
		Notify.send(owner, `Gave {who} {Format.money(amount)}.`, "success")
	end
end

local function startEvent(owner: Player, args: { string })
	local variant = string.lower(args[2] or "")
	if not EventService.begin(variant) then
		local names = {}
		for _, def in LuckEvents.list do
			table.insert(names, def.variant)
		end
		Notify.send(owner, `Usage: /event <{table.concat(names, " | ")}>`, "error")
	end
end

-- Adds an owner-only chat command that runs `handler` with the message split into words.
local function addCommand(alias: string, handler: (Player, { string }) -> ())
	local command = Instance.new("TextChatCommand")
	command.Name = string.sub(alias, 2) .. "Command"
	command.PrimaryAlias = alias
	command.Parent = TextChatService

	command.Triggered:Connect(function(source: TextSource, text: string)
		local player = Players:GetPlayerByUserId(source.UserId)
		if not player or not isOwner(player) then
			return
		end
		handler(player, string.split(text, " "))
	end)
end

function AdminService.start()
	addCommand("/kick", kick)
	addCommand("/event", startEvent)
	addCommand("/reset", reset)
	addCommand("/tag", tag)
	addCommand("/cash", giveCash)
	for alias, passId in GIFT_COMMANDS do
		addCommand(alias, giftPass(alias, passId))
	end
end

return AdminService
