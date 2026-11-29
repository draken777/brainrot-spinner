--!strict
-- When anyone rolls something rare (see DiceService), everyone gets a line in the chat, in that
-- roll's color: rainbow letters for Rainbow, the mutation's color for other mutations, else the
-- rarity's color. Secret and Rainbow rolls also play a short jingle for the roller. Also puts a tag
-- (Config/Tags, e.g. [VIP]) in front of a player's chat messages.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextChatService = game:GetService("TextChatService")

local Net = require(ReplicatedStorage.Shared.Net)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Tags = require(ReplicatedStorage.Shared.Config.Tags)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local Components = require(script.Parent.Parent.Ui.Components)

local AnnouncementController = {}

local RAINBOW = {
	Color3.fromRGB(255, 80, 80),
	Color3.fromRGB(255, 170, 50),
	Color3.fromRGB(255, 230, 60),
	Color3.fromRGB(90, 230, 110),
	Color3.fromRGB(80, 170, 255),
	Color3.fromRGB(190, 110, 255),
}

local function escape(text: string): string
	return (text:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

local function colored(text: string, color: Color3): string
	return `<font color="#{color:ToHex()}">{escape(text)}</font>`
end

-- Each letter a different color, cycling through the rainbow.
local function rainbow(text: string): string
	local parts, i = {}, 0
	for _, code in utf8.codes(text) do
		local char = utf8.char(code)
		if char == " " then
			table.insert(parts, " ")
		else
			i += 1
			table.insert(parts, colored(char, RAINBOW[(i - 1) % #RAINBOW + 1]))
		end
	end
	return table.concat(parts)
end

local function message(who: string, name: string, rarity: string, variant: string): string
	local def = Variants.byId[variant]
	local mutated = def ~= nil and variant ~= Variants.NORMAL
	local kind = if mutated then string.upper(def.displayName) else string.upper(rarity)
	local text = `[{kind} ROLL] {who} got {name}!`
	if variant == "rainbow" then
		return `<b>{rainbow(text)}</b>`
	end
	local base = if mutated
		then def.color
		else (Rarities[rarity :: any] and Rarities[rarity :: any].color or Color3.new(1, 1, 1))
	-- Dark colors (like Galaxy purple) are lightened a bit so they read on the chat background.
	return `<b>{colored(text, base:Lerp(Color3.new(1, 1, 1), 0.25))}</b>`
end

local function post(text: string)
	local channels = TextChatService:FindFirstChild("TextChannels")
	local general = channels and channels:FindFirstChild("RBXGeneral")
	if general and general:IsA("TextChannel") then
		general:DisplaySystemMessage(text)
	end
end

function AnnouncementController.start()
	Net.event("Announce").OnClientEvent
		:Connect(
			function(who: string, name: string, rarity: string, variant: string, rollerId: number?)
				post(message(who, name, rarity, variant))
				-- Everyone sees the message, but only the player who rolled it hears the jingle.
				local mine = rollerId == Players.LocalPlayer.UserId
				if mine and (rarity == "Secret" or rarity == "Divine" or variant == "rainbow") then
					Components.playSound("bigWin", 0.5)
				end
			end
		)
	TextChatService.OnIncomingMessage = function(
		incoming: TextChatMessage
	): TextChatMessageProperties?
		local source = incoming.TextSource
		local speaker = source and Players:GetPlayerByUserId(source.UserId)
		local tag = speaker and Tags.byId[speaker:GetAttribute("Tag") :: any]
		if not tag then
			return nil
		end
		local properties = Instance.new("TextChatMessageProperties")
		local label = colored("[" .. tag.displayName .. "]", tag.color)
		properties.PrefixText = `<b>{label}</b> {incoming.PrefixText}`
		return properties
	end
end

return AnnouncementController
