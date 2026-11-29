--!strict
-- Robux game passes (Config/GamePasses): checks what each player owns when they join and handles
-- passes bought in game. The owner can also gift a pass (saved in data.giftedPasses) or give a
-- tag like VIP (Config/Tags) that comes with passes. Ownership is the player attribute
-- "Pass_<id>"; the services that a pass changes read it from there. The tag is the player
-- attribute "Tag", which the client shows in chat.
local MarketplaceService = game:GetService("MarketplaceService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Tags = require(ReplicatedStorage.Shared.Config.Tags)
local Notify = require(script.Parent.Parent.Util.Notify)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)
local UpgradeService = require(script.Parent.UpgradeService)

local GamePassService = {}

local function grant(player: Player, def: GamePasses.GamePassDef)
	player:SetAttribute(`Pass_{def.id}`, true)
	if def.id == "speed" then
		UpgradeService.applyWalkSpeed(player)
	elseif def.id == "autoCollect" then
		-- Hand over whatever was already waiting on the cash pads.
		local data = DataService.get(player)
		if data and data.uncollected >= 1 then
			CashService.earn(player, math.floor(data.uncollected))
			data.uncollected = 0
			data.padCash = {}
		end
	end
end

local function checkOwnership(player: Player)
	local data = DataService.get(player)
	local tag = data and Tags.byId[data.tag]
	player:SetAttribute("Tag", if tag then tag.id else nil)
	for _, def in GamePasses.list do
		if data and (data.giftedPasses[def.id] or (tag and table.find(tag.passes, def.id))) then
			grant(player, def)
		elseif def.passId ~= 0 then
			local ok, owns = pcall(
				MarketplaceService.UserOwnsGamePassAsync,
				MarketplaceService,
				player.UserId,
				def.passId
			)
			if ok and owns then
				grant(player, def)
			end
		end
	end
end

local function onPurchaseFinished(player: Player, passId: number, purchased: boolean)
	if not purchased then
		return
	end
	for _, def in GamePasses.list do
		if def.passId == passId then
			grant(player, def)
			Notify.send(player, `Thanks! You now have {def.displayName}.`, "reward")
		end
	end
end

-- Gives a player a pass for free, for good (owner commands, see AdminService).
function GamePassService.gift(player: Player, passId: string): boolean
	local data = DataService.get(player)
	local def = GamePasses.byId[passId]
	if not data or not def then
		return false
	end
	data.giftedPasses[passId] = true
	DataService.markChanged(player)
	grant(player, def)
	Notify.send(player, `You got {def.displayName} from the game owner!`, "reward")
	return true
end

-- Gives a player a tag (with its passes), or takes it away with tagId "" (passes they didn't
-- buy or get as a gift go too).
function GamePassService.setTag(player: Player, tagId: string): boolean
	local data = DataService.get(player)
	if not data or (tagId ~= "" and not Tags.byId[tagId]) then
		return false
	end
	local old = Tags.byId[data.tag]
	data.tag = tagId
	DataService.markChanged(player)
	if old then
		for _, passId in old.passes do
			player:SetAttribute(`Pass_{passId}`, nil)
		end
		UpgradeService.applyWalkSpeed(player)
	end
	task.spawn(checkOwnership, player)
	local tag = Tags.byId[tagId]
	if tag then
		Notify.send(player, `You are now {tag.displayName}! You got all its boosts.`, "reward")
	end
	return true
end

function GamePassService.start()
	DataService.profileLoaded:Connect(checkOwnership)
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(onPurchaseFinished)
end

return GamePassService
